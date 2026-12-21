"""Configure Gemini File Search and index saved Help Center articles."""

import os
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from time import monotonic, sleep
from typing import Literal
from uuid import uuid4

import httpx
import httpx2
from dotenv import dotenv_values
from google import genai
from google.genai import errors, types

from src.source_ingestion import SourceArticle

_DOTENV_PATH = Path(__file__).resolve().parents[1] / ".env"
_EMBEDDING_MODEL = "models/gemini-embedding-001"
_REQUEST_TIMEOUT = 15
_INDEX_TIMEOUT = 120
_POLL_INTERVAL = 5
_TRANSPORT_ERRORS = (httpx.TransportError, httpx2.TransportError)
BATCH_STOP_CODES = frozenset({401, 403, 429, 503})


class GeminiSetupError(Exception):
    """Gemini configuration or store setup could not be completed."""


@dataclass(frozen=True)
class GeminiConfig:
    api_key: str = field(repr=False)
    store_name: str | None = None


@dataclass
class IndexingResult:
    article_id: int
    locale: str
    upload_attempt_id: str
    store: str
    outcome: Literal["indexed", "failed", "unresolved"] = "unresolved"
    operation_name: str | None = None
    document_name: str | None = None
    chunk_count: int | None = None
    stage: str | None = None
    status_code: int | None = None
    reason: str | None = None


def load_gemini_config(dotenv_path: Path = _DOTENV_PATH) -> GeminiConfig:
    """Validate local settings with the process environment taking precedence."""
    values = dotenv_values(dotenv_path, interpolate=False)
    api_key = (
        os.environ.get("GEMINI_API_KEY", "").strip()
        or os.environ.get("API_KEY", "").strip()
        or (values.get("GEMINI_API_KEY") or "").strip()
        or (values.get("API_KEY") or "").strip()
    )
    if not api_key:
        raise GeminiSetupError("Set GEMINI_API_KEY or API_KEY in the environment or local .env.")

    store_variable = "GEMINI_FILE_SEARCH_STORE"
    store_name = (os.environ.get(store_variable, values.get(store_variable)) or "").strip()
    if store_name and not re.fullmatch(r"fileSearchStores/[a-z0-9-]+", store_name):
        raise GeminiSetupError(f"Set {store_variable} to a fileSearchStores/... resource name.")
    return GeminiConfig(api_key=api_key, store_name=store_name or None)


def open_gemini_client(config: GeminiConfig) -> genai.Client:
    """Open a client without resolving a store. The caller owns its lifetime."""
    return genai.Client(
        api_key=config.api_key,
        vertexai=False,
        http_options=types.HttpOptions(
            api_version="v1beta",
            timeout=_REQUEST_TIMEOUT * 1000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )


def resolve_store(client: genai.Client, config: GeminiConfig) -> str:
    """Reuse a configured store, or create one once an upload is ready."""
    operation = "lookup" if config.store_name else "creation"
    try:
        if config.store_name:
            store = client.file_search_stores.get(name=config.store_name)
            if store.name != config.store_name or store.embedding_model != _EMBEDDING_MODEL:
                raise GeminiSetupError(
                    "Could not verify the configured File Search Store with gemini-embedding-001."
                )
        else:
            store = client.file_search_stores.create(
                config=types.CreateFileSearchStoreConfig(
                    display_name="Help Center articles",
                    embedding_model=_EMBEDDING_MODEL,
                )
            )
    except errors.APIError as exc:
        reason = "provider rejected the request"
        if exc.code in (401, 403):
            provider_message = (exc.message or "").lower()
            if "billing" in provider_message or "paid tier" in provider_message:
                reason = "billing or project tier restriction"
            else:
                reason = "access denied"
        elif exc.code == 404:
            reason = "store not found"
        raise GeminiSetupError(
            f"Gemini store {operation} failed (HTTP {exc.code}): {reason}."
        ) from None

    if not store.name:
        raise GeminiSetupError("Gemini did not return a File Search Store resource name.")
    return store.name


def upload_document(
    client: genai.Client, store_name: str, article: SourceArticle, markdown_path: Path, *,
    attempt_id: str | None = None, markdown_bytes: bytes | None = None,
    on_reference: Callable[[str], None] | None = None,
) -> IndexingResult:
    """Submit saved Markdown once and verify the resulting document's state."""
    result = IndexingResult(article.article_id, article.locale, attempt_id or uuid4().hex, store_name)
    try:
        if markdown_bytes is None:
            markdown_bytes = markdown_path.read_bytes()
    except OSError:
        result.outcome = "failed"
        result.stage = "upload"
        result.reason = "Could not read the saved Markdown file."
        return result

    metadata = {
        "article_id": str(article.article_id),
        "locale": article.locale,
        "title": article.title,
        "article_url": article.canonical_url,
        "updated_at": article.updated_at,
        "edited_at": article.edited_at,
        "created_at": article.created_at,
        "upload_attempt_id": result.upload_attempt_id,
    }
    config = types.UploadToFileSearchStoreConfig(
        display_name=markdown_path.name,
        mime_type="text/plain",
        custom_metadata=[
            types.CustomMetadata(key=key, string_value=value)
            for key, value in metadata.items() if value is not None
        ],
        chunking_config=types.ChunkingConfig(white_space_config=types.WhiteSpaceConfig(
            max_tokens_per_chunk=512, max_overlap_tokens=100,
        )),
    )
    operation = None
    try:
        with BytesIO(markdown_bytes) as markdown:
            operation = client.file_search_stores.upload_to_file_search_store(
                file_search_store_name=store_name, file=markdown, config=config,
            )
    except errors.APIError as exc:
        _record_api_error(result, "upload", exc)
        if exc.code not in (408, 429) and not 500 <= exc.code < 600:
            result.outcome = "failed"
            return result
        if exc.code in BATCH_STOP_CODES:
            return result
    except (*_TRANSPORT_ERRORS, KeyError):
        # The SDK can raise KeyError if the resumable upload URL is missing.
        result.stage = "upload"
        result.reason = "No usable upload acknowledgment was received. The provider outcome is unknown."

    deadline = monotonic() + _INDEX_TIMEOUT
    if operation is not None:
        result.operation_name = operation.name
        if on_reference and operation.name:
            on_reference(operation.name)
        # Leave time to check documents even when the operation never returns a result.
        poll_until = deadline - _REQUEST_TIMEOUT
        while operation.name and not operation.done and monotonic() + _POLL_INTERVAL < poll_until:
            sleep(_POLL_INTERVAL)
            if monotonic() >= poll_until:
                break
            try:
                operation = client.operations.get(operation, config=_read_config(poll_until))
            except errors.APIError as exc:
                _record_api_error(result, "polling", exc)
                if exc.code in BATCH_STOP_CODES:
                    return result
                break
            except _TRANSPORT_ERRORS:
                break
        if operation.error:
            result.outcome = "failed"
            result.stage = "polling"
            result.status_code = operation_error_status(operation.error)
            result.reason = "The provider reported an indexing operation failure."
            return result
        if operation.response and operation.response.document_name:
            name = operation.response.document_name
            if name.startswith(f"{store_name}/documents/"):
                result.document_name = name

    return _verify_document(client, result, deadline)


def operation_error_status(error: dict) -> int | None:
    return {7: 403, 8: 429, 14: 503, 16: 401}.get(error.get("code"))


def _record_api_error(result: IndexingResult, stage: str, error: errors.APIError) -> None:
    result.stage = stage
    result.status_code = error.code
    message = (error.message or "").lower()
    if error.code in (401, 403) and ("billing" in message or "paid tier" in message):
        result.reason = "Gemini billing or project tier restriction."
    elif error.code in (401, 403):
        result.reason = "Gemini access denied."
    elif error.code == 429:
        result.reason = "Gemini quota or rate limit reached."
    elif error.code == 503:
        result.reason = "Gemini service unavailable."
    else:
        result.reason = "Gemini returned an API error."


def _read_config(deadline: float) -> dict:
    timeout = min(_REQUEST_TIMEOUT, deadline - monotonic())
    return {"http_options": {"timeout": max(1, int(timeout * 1000))}}


def _find_attempt(documents, result: IndexingResult, deadline: float) -> types.Document | None:
    match = None
    page_token = None
    seen_tokens = set()
    while monotonic() < deadline:
        config = _read_config(deadline)
        if page_token:
            config["page_token"] = page_token
        page = documents.list(parent=result.store, config=config)
        for document in page.page:
            if not document.name or not document.name.startswith(f"{result.store}/documents/"):
                continue
            if any(
                item.key == "upload_attempt_id" and item.string_value == result.upload_attempt_id
                for item in document.custom_metadata or ()
            ):
                if match is not None:
                    return None
                match = document
        page_token = page.config.get("page_token")
        if not page_token:
            return match
        if page_token in seen_tokens:
            return None
        seen_tokens.add(page_token)
    return None


def _verify_document(client: genai.Client, result: IndexingResult, deadline: float) -> IndexingResult:
    documents = client.file_search_stores.documents
    while monotonic() < deadline:
        try:
            if result.document_name:
                document = documents.get(name=result.document_name, config=_read_config(deadline))
                if document.name != result.document_name:
                    document = None
            else:
                document = _find_attempt(documents, result, deadline)
        except errors.APIError as exc:
            _record_api_error(result, "verification", exc)
            if exc.code in BATCH_STOP_CODES or (exc.code not in (404, 408) and not 500 <= exc.code < 600):
                return result
            document = None
        except _TRANSPORT_ERRORS:
            document = None

        if document is not None:
            result.document_name = document.name
            if document.state == types.DocumentState.STATE_ACTIVE:
                result.outcome = "indexed"
                count = getattr(document, "chunk_count", None)
                result.chunk_count = count if type(count) is int and count >= 0 else None
                result.stage = result.status_code = result.reason = None
                return result
            if document.state == types.DocumentState.STATE_FAILED:
                result.outcome = "failed"
                result.stage = "verification"
                result.status_code = None
                result.reason = "Gemini reported STATE_FAILED for the document."
                return result
        remaining = deadline - monotonic()
        if remaining > 0:
            sleep(min(_POLL_INTERVAL, remaining))

    if result.reason is None:
        result.stage = "verification"
        result.reason = "Indexing deadline reached without a confirmed active or failed document."
    return result
