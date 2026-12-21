from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest
from google.genai import errors, types

from src import knowledge_indexing as indexing
from src.source_ingestion import SourceArticle


@pytest.fixture
def dotenv_file(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_FILE_SEARCH_STORE", raising=False)
    path = tmp_path / ".env"
    path.write_text(
        "GEMINI_API_KEY=dummy-file-key\nGEMINI_FILE_SEARCH_STORE=fileSearchStores/from-file\n",
        encoding="utf-8",
    )
    return path


def test_dotenv_supplies_unset_configuration(dotenv_file):
    config = indexing.load_gemini_config(dotenv_file)

    assert isinstance(config, indexing.GeminiConfig)
    assert config.api_key == "dummy-file-key"
    assert config.store_name == "fileSearchStores/from-file"
    assert "dummy-file-key" not in repr(config)


def test_environment_overrides_dotenv(dotenv_file, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-environment-key")
    monkeypatch.setenv("GEMINI_FILE_SEARCH_STORE", "fileSearchStores/from-environment")

    config = indexing.load_gemini_config(dotenv_file)

    assert isinstance(config, indexing.GeminiConfig)
    assert config.api_key == "dummy-environment-key"
    assert config.store_name == "fileSearchStores/from-environment"


@pytest.mark.parametrize(
    ("gemini_env", "alias_env", "gemini_file", "alias_file", "expected"),
    [
        (None, "runtime-alias", "file-gemini", "file-alias", "runtime-alias"),
        ("runtime-gemini", "runtime-alias", None, None, "runtime-gemini"),
        (" ", " runtime-alias ", "file-gemini", None, "runtime-alias"),
        (None, None, "file-gemini", "file-alias", "file-gemini"),
        ("", " ", None, "file-alias", "file-alias"),
        (" ", "", None, None, None),
    ],
)
def test_gemini_key_precedence(dotenv_file, monkeypatch, gemini_env, alias_env, gemini_file, alias_file, expected):
    variables = ("GEMINI_API_KEY", "API_KEY")
    for name, value in zip(variables, (gemini_env, alias_env)):
        if value is not None:
            monkeypatch.setenv(name, value)
    dotenv_file.write_text(
        "".join(f"{name}={value}\n" for name, value in zip(variables, (gemini_file, alias_file)) if value),
        encoding="utf-8",
    )

    if expected is None:
        with pytest.raises(indexing.GeminiSetupError, match="GEMINI_API_KEY or API_KEY"):
            indexing.load_gemini_config(dotenv_file)
    else:
        config = indexing.load_gemini_config(dotenv_file)
        assert config.api_key == expected
        assert expected not in repr(config)


def test_blank_environment_store_unsets_optional_dotenv_value(dotenv_file, monkeypatch):
    monkeypatch.setenv("GEMINI_FILE_SEARCH_STORE", " ")

    config = indexing.load_gemini_config(dotenv_file)

    assert isinstance(config, indexing.GeminiConfig)
    assert config.store_name is None


def test_missing_key_fails_when_dotenv_does_not_exist(dotenv_file):
    dotenv_file.unlink()

    with pytest.raises(indexing.GeminiSetupError, match="GEMINI_API_KEY"):
        indexing.load_gemini_config(dotenv_file)


def test_invalid_store_fails_without_echoing_input(dotenv_file, monkeypatch):
    monkeypatch.setenv("GEMINI_FILE_SEARCH_STORE", "malformed-private-value")

    with pytest.raises(indexing.GeminiSetupError, match="fileSearchStores/") as exc:
        indexing.load_gemini_config(dotenv_file)

    assert "malformed-private-value" not in str(exc.value)


def test_opening_client_defers_new_store_until_requested(monkeypatch):
    client = Mock()
    client.file_search_stores.create.return_value = types.FileSearchStore(
        name="fileSearchStores/new-store",
    )
    factory = Mock(return_value=client)
    monkeypatch.setattr(indexing.genai, "Client", factory)
    config = indexing.GeminiConfig(api_key="dummy-key")

    assert indexing.open_gemini_client(config) is client
    factory.assert_called_once()
    assert factory.call_args.kwargs["api_key"] == "dummy-key"
    assert factory.call_args.kwargs["vertexai"] is False
    assert factory.call_args.kwargs["http_options"].api_version == "v1beta"
    client.file_search_stores.create.assert_not_called()

    assert indexing.resolve_store(client, config) == "fileSearchStores/new-store"
    client.file_search_stores.get.assert_not_called()
    client.file_search_stores.create.assert_called_once()
    assert client.file_search_stores.create.call_args.kwargs["config"].embedding_model == (
        "models/gemini-embedding-001"
    )


def test_configured_store_reused_by_full_resource_name():
    name = "fileSearchStores/existing-store"
    config = indexing.GeminiConfig(api_key="dummy-key", store_name=name)
    client = Mock()
    client.file_search_stores.get.return_value = types.FileSearchStore(
        name=name, embedding_model="models/gemini-embedding-001"
    )

    assert indexing.resolve_store(client, config) == name
    client.file_search_stores.get.assert_called_once_with(name=name)
    client.file_search_stores.create.assert_not_called()


@pytest.mark.parametrize("model", ["models/gemini-embedding-2", None])
def test_incompatible_or_unverified_embedding_fails_without_replacement(model):
    name = "fileSearchStores/existing-store"
    config = indexing.GeminiConfig(api_key="dummy-key", store_name=name)
    client = Mock()
    client.file_search_stores.get.return_value = types.FileSearchStore(name=name, embedding_model=model)

    with pytest.raises(indexing.GeminiSetupError, match="gemini-embedding-001"):
        indexing.resolve_store(client, config)

    client.file_search_stores.create.assert_not_called()


@pytest.mark.parametrize(
    ("store_name", "operation", "code", "status", "provider_message", "reason"),
    [
        ("fileSearchStores/existing-store", "get", 403, "PERMISSION_DENIED", "Access denied", "access"),
        ("fileSearchStores/existing-store", "get", 404, "NOT_FOUND", "Store missing", "not found"),
        (None, "create", 403, "PERMISSION_DENIED", "Set up billing to upgrade", "billing"),
    ],
)
def test_store_api_errors_are_sanitized(store_name, operation, code, status, provider_message, reason):
    config = indexing.GeminiConfig(api_key="dummy-key", store_name=store_name)
    client = Mock()
    getattr(client.file_search_stores, operation).side_effect = errors.ClientError(
        code, {"error": {"message": f"{provider_message}: dummy-key", "status": status}}
    )

    with pytest.raises(indexing.GeminiSetupError, match=rf"HTTP {code}.*{reason}") as exc:
        indexing.resolve_store(client, config)

    assert "dummy-key" not in str(exc.value)
    assert exc.value.__suppress_context__
    assert client.file_search_stores.create.call_count == (operation == "create")


STORE = "fileSearchStores/test-store"
OPERATION = f"{STORE}/upload/operations/test-upload"
DOCUMENT = f"{STORE}/documents/test-document"


@pytest.fixture
def saved_article(tmp_path):
    article = SourceArticle(
        article_id=101, locale="en-us", title="Résumé",
        canonical_url="https://support.optisigns.com/hc/en-us/articles/101",
        updated_at="2026-01-02T00:00:00Z", created_at="2026-01-01T00:00:00Z",
        edited_at=None, body="<p>Guide</p>", section_id=None,
    )
    markdown = tmp_path / "en-us-101.md"
    markdown.write_bytes(f"Article URL: {article.canonical_url}\n\n# Résumé\n".encode())
    return article, markdown


@pytest.fixture
def fake_clock(monkeypatch):
    clock = SimpleNamespace(now=0, waits=[])

    def sleep(seconds):
        clock.waits.append(seconds)
        clock.now += seconds

    monkeypatch.setattr(indexing, "monotonic", lambda: clock.now)
    monkeypatch.setattr(indexing, "sleep", sleep)
    return clock


@pytest.fixture
def provider(fake_clock):
    client = Mock()
    stores = client.file_search_stores
    stores.upload_to_file_search_store.return_value = completed_upload()
    stores.documents.get.return_value = types.Document(name=DOCUMENT, state="STATE_ACTIVE")
    stores.documents.list.return_value = SimpleNamespace(page=[], config={})
    return client


def completed_upload():
    return types.UploadToFileSearchStoreOperation(
        name=OPERATION, done=True,
        response=types.UploadToFileSearchStoreResponse(document_name=DOCUMENT),
    )


def attempt_document(attempt_id, name=DOCUMENT):
    return types.Document(name=name, state="STATE_ACTIVE", custom_metadata=[
        types.CustomMetadata(key="upload_attempt_id", string_value=attempt_id),
    ])


def uploaded_attempt(client):
    config = client.file_search_stores.upload_to_file_search_store.call_args.kwargs["config"]
    return next(item.string_value for item in config.custom_metadata if item.key == "upload_attempt_id")


def test_preallocated_attempt_and_snapshot_reach_provider(saved_article, provider):
    article, path = saved_article
    stores = provider.file_search_stores
    references = []

    def upload(*, file, **kwargs):
        assert file.read() == b"persisted snapshot"
        assert uploaded_attempt(provider) == "persisted-attempt"
        return types.UploadToFileSearchStoreOperation(name=OPERATION)

    def poll(*args, **kwargs):
        assert references == [OPERATION]
        return completed_upload()

    stores.upload_to_file_search_store.side_effect = upload
    provider.operations.get.side_effect = poll
    result = indexing.upload_document(
        provider, STORE, article, path, attempt_id="persisted-attempt",
        markdown_bytes=b"persisted snapshot", on_reference=references.append,
    )
    assert result.outcome == "indexed"
    assert result.upload_attempt_id == "persisted-attempt"


def test_uploads_saved_bytes_and_verifies_the_named_document(saved_article, provider, fake_clock):
    article, markdown = saved_article
    stores = provider.file_search_stores
    pending = types.UploadToFileSearchStoreOperation(name=OPERATION)

    def upload(*, file_search_store_name, file, config):
        assert file_search_store_name == STORE
        assert file.read() == markdown.read_bytes()
        assert config.display_name == markdown.name
        assert config.mime_type == "text/plain"
        chunking = config.chunking_config.white_space_config
        assert (chunking.max_tokens_per_chunk, chunking.max_overlap_tokens) == (512, 100)
        assert {item.key: item.string_value for item in config.custom_metadata} == {
            "article_id": "101", "locale": "en-us", "title": "Résumé",
            "article_url": article.canonical_url, "updated_at": article.updated_at,
            "created_at": article.created_at, "upload_attempt_id": uploaded_attempt(provider),
        }
        return pending

    stores.upload_to_file_search_store.side_effect = upload
    provider.operations.get.return_value = completed_upload()

    result = indexing.upload_document(provider, STORE, article, markdown)

    assert result is not None
    assert (result.outcome, result.article_id, result.locale) == ("indexed", 101, "en-us")
    assert (result.store, result.operation_name, result.document_name) == (STORE, OPERATION, DOCUMENT)
    assert result.upload_attempt_id == uploaded_attempt(provider)
    assert fake_clock.waits == [5]
    assert stores.documents.get.call_args.kwargs["name"] == DOCUMENT
    stores.documents.list.assert_not_called()


@pytest.mark.parametrize(("state", "outcome"), [
    ("STATE_FAILED", "failed"), ("STATE_PENDING", "unresolved"), (None, "unresolved"),
])
def test_only_active_documents_count_as_indexed(saved_article, provider, fake_clock, state, outcome):
    provider.file_search_stores.documents.get.return_value = types.Document(name=DOCUMENT, state=state)

    result = indexing.upload_document(provider, STORE, *saved_article)

    assert result is not None
    assert result.outcome == outcome
    assert result.document_name == DOCUMENT
    assert result.reason
    assert fake_clock.now <= 120
    provider.file_search_stores.upload_to_file_search_store.assert_called_once()


def test_pending_document_can_become_active(saved_article, provider, fake_clock):
    provider.file_search_stores.documents.get.side_effect = [
        types.Document(name=DOCUMENT, state="STATE_PENDING"),
        types.Document(name=DOCUMENT, state="STATE_ACTIVE"),
    ]

    result = indexing.upload_document(provider, STORE, *saved_article)

    assert result is not None
    assert result.outcome == "indexed"
    assert fake_clock.waits == [5]


def test_pending_operation_stops_at_deadline_with_its_reference(saved_article, provider, fake_clock):
    pending = types.UploadToFileSearchStoreOperation(name=OPERATION)
    provider.file_search_stores.upload_to_file_search_store.return_value = pending
    provider.operations.get.return_value = pending

    result = indexing.upload_document(provider, STORE, *saved_article)

    assert result is not None
    assert result.outcome == "unresolved"
    assert result.operation_name == OPERATION
    assert fake_clock.now == 120
    assert 1 <= provider.operations.get.call_count <= 24
    assert all(0 < seconds <= 5 for seconds in fake_clock.waits)


@pytest.mark.parametrize("upload_error", [
    None,
    httpx.ReadTimeout("private transport detail"),
    KeyError("The SDK did not receive a resumable upload URL"),
])
def test_resolves_missing_document_reference_by_paginated_attempt_match(
    saved_article, provider, upload_error,
):
    stores = provider.file_search_stores
    stores.upload_to_file_search_store.return_value = types.UploadToFileSearchStoreOperation(
        name=OPERATION, done=True,
    )
    if upload_error:
        stores.upload_to_file_search_store.side_effect = upload_error

    def page(*, parent, config):
        assert parent == STORE
        if config.get("page_token"):
            return SimpleNamespace(page=[attempt_document(uploaded_attempt(provider))], config={})
        return SimpleNamespace(page=[attempt_document("another-attempt")], config={"page_token": "next"})

    stores.documents.list.side_effect = page

    result = indexing.upload_document(provider, STORE, *saved_article)

    assert result is not None
    assert result.outcome == "indexed"
    assert result.document_name == DOCUMENT
    assert result.operation_name == (None if upload_error else OPERATION)
    stores.upload_to_file_search_store.assert_called_once()
    assert stores.documents.list.call_count == 2


@pytest.mark.parametrize("matched", [0, 2])
def test_ambiguous_write_is_not_repeated_without_a_unique_match(saved_article, provider, matched):
    stores = provider.file_search_stores
    stores.upload_to_file_search_store.side_effect = errors.ServerError(
        500, {"error": {"message": "private provider detail"}},
    )

    def page(**kwargs):
        documents = [attempt_document(uploaded_attempt(provider), f"{DOCUMENT}-{n}") for n in range(matched)]
        return SimpleNamespace(page=documents, config={})

    stores.documents.list.side_effect = page

    result = indexing.upload_document(provider, STORE, *saved_article)

    assert result is not None
    assert result.outcome == "unresolved"
    assert result.document_name is None
    assert result.upload_attempt_id == uploaded_attempt(provider)
    assert "private provider detail" not in str(result)
    stores.upload_to_file_search_store.assert_called_once()


@pytest.mark.parametrize("code", [429, 503])
@pytest.mark.parametrize("stage", ["upload", "verification"])
def test_quota_or_unavailable_error_stops_remote_requests(saved_article, provider, code, stage):
    stores = provider.file_search_stores
    error = errors.APIError(code, {"error": {"message": "private provider detail"}})
    call = stores.upload_to_file_search_store if stage == "upload" else stores.documents.get
    call.side_effect = error

    result = indexing.upload_document(provider, STORE, *saved_article)

    assert (result.outcome, result.stage, result.status_code) == ("unresolved", stage, code)
    assert "private provider detail" not in str(result)
    call.assert_called_once()
    stores.documents.list.assert_not_called()


def test_billing_denial_provides_sanitized_stage_and_status(saved_article, provider):
    stores = provider.file_search_stores
    stores.upload_to_file_search_store.side_effect = errors.ClientError(
        403, {"error": {"message": "Billing required, private provider detail"}},
    )

    result = indexing.upload_document(provider, STORE, *saved_article)

    assert result is not None
    assert (result.outcome, result.stage, result.status_code) == ("failed", "upload", 403)
    assert "billing" in result.reason
    assert "private provider detail" not in str(result)
    stores.documents.list.assert_not_called()


def test_missing_markdown_fails_without_a_provider_write(saved_article, provider):
    article, markdown = saved_article
    markdown.unlink()

    result = indexing.upload_document(provider, STORE, article, markdown)

    assert result is not None
    assert (result.outcome, result.stage) == ("failed", "upload")
    provider.file_search_stores.upload_to_file_search_store.assert_not_called()


@pytest.mark.parametrize("chunk_count", [None, 0, 4])
def test_reports_only_explicit_nonnegative_provider_chunk_count(saved_article, provider, chunk_count):
    provider.file_search_stores.documents.get.return_value = SimpleNamespace(
        name=DOCUMENT, state="STATE_ACTIVE", chunk_count=chunk_count,
    )

    result = indexing.upload_document(provider, STORE, *saved_article)

    assert result is not None
    assert result.outcome == "indexed"
    assert result.chunk_count == chunk_count
