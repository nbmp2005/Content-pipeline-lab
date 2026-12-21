"""Store-scoped incremental article synchronization."""

import hashlib
import json
import os
import re
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

import httpx
import httpx2
from google import genai
from google.genai import errors, types

from src import knowledge_indexing as indexing
from src.source_ingestion import SourceArticle

_HASH_SCHEME = "sha256-markdown-v1"
_TRANSPORT_ERRORS = (httpx.TransportError, httpx2.TransportError)


class SyncError(Exception):
    """The sync cannot safely proceed."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def content_hash(snapshot: bytes) -> str:
    header, body = _markdown_parts(snapshot)
    return _hash_fields(header, body)


def _hash_fields(header: dict[str, str], body: str) -> str:
    fields = [json.loads(header["Title"]), header["Article URL"], body]
    serialized = json.dumps(fields, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _markdown_parts(snapshot: bytes) -> tuple[dict[str, str], str]:
    header, body = snapshot.decode("utf-8").split("\n\n", 1)
    return dict(line.split(": ", 1) for line in header.splitlines()), body


def _resource(value: object, prefix: str) -> bool:
    return isinstance(value, str) and re.fullmatch(re.escape(prefix) + r"[a-z0-9-]+", value) is not None


def _is_hash(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def _validate_state(state: object, store: str) -> None:
    if not isinstance(state, dict) or (
        type(state.get("version")) is not int or state["version"] != 1
        or state.get("store") != store or state.get("hash_scheme") != _HASH_SCHEME
    ):
        raise SyncError("Invalid sync manifest scope or version.")
    confirmed, pending = state.get("confirmed"), state.get("pending")
    if not isinstance(confirmed, dict) or not isinstance(pending, dict):
        raise SyncError("Invalid sync manifest entries.")
    doc_prefix = f"{store}/documents/"
    for entries in (confirmed, pending):
        if any(not re.fullmatch(r"[a-z]{2}-[a-z]{2}/[1-9][0-9]*", key) or not isinstance(item, dict)
               for key, item in entries.items()):
            raise SyncError("Invalid sync manifest article key or entry.")
    for item in confirmed.values():
        if not _is_hash(item.get("content_hash")) or not _resource(item.get("document_name"), doc_prefix):
            raise SyncError("Invalid confirmed sync entry.")
    attempts = set()
    for key, item in pending.items():
        attempt = item.get("attempt_id")
        phase = item.get("phase")
        prior, replacement = item.get("prior_document_name"), item.get("replacement_document_name")
        if (not _is_hash(item.get("target_hash")) or not _resource(attempt, "") or attempt in attempts
                or phase not in ("upload_prepared", "retirement_prepared")
                or prior != confirmed.get(key, {}).get("document_name")
                or (replacement is not None and (not _resource(replacement, doc_prefix) or replacement == prior))
                or (phase == "retirement_prepared" and (not prior or not replacement))
                or ("operation_name" in item and not _resource(item["operation_name"], f"{store}/upload/operations/"))):
            raise SyncError("Invalid pending sync entry.")
        attempts.add(attempt)


class SyncManifest:
    def __init__(self, path: Path, store: str):
        self.path = path
        self.store = store
        try:
            self.state = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.state = {"version": 1, "hash_scheme": _HASH_SCHEME, "store": store, "confirmed": {}, "pending": {}}
        except (OSError, ValueError):
            raise SyncError("Could not read the sync manifest.") from None
        _validate_state(self.state, self.store)

    def publish(self, state: dict) -> None:
        _validate_state(state, self.store)
        temporary = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", newline="\n", dir=self.path.parent,
                prefix=f"{self.path.stem}-", suffix=".tmp", delete=False,
            ) as file:
                temporary = Path(file.name)
                json.dump(state, file, sort_keys=True, indent=2)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, self.path)
        except OSError:
            if temporary:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
            raise SyncError("Could not publish the sync manifest.") from None
        self.state = state


@contextmanager
def open_manifest(state_dir: Path, store: str):
    if not _resource(store, "fileSearchStores/"):
        raise SyncError("Sync requires a valid File Search Store resource name.")
    path = state_dir / f"sync-{store.split('/')[1]}.json"
    lock_path = path.with_suffix(".json.lock")
    try:
        state_dir.mkdir(parents=True, exist_ok=True)
        if path.is_symlink() or lock_path.is_symlink():
            raise SyncError("Unsafe sync manifest or lock path.")
        lock = lock_path.open("a+b")
    except OSError:
        raise SyncError("Could not open the sync manifest lock.") from None
    with lock:
        try:
            if os.name == "nt":
                import msvcrt

                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise SyncError("The sync manifest is locked by another run.") from None
        yield SyncManifest(path, store)


def _metadata(document: types.Document, key: str) -> str | None:
    values = {item.string_value for item in document.custom_metadata or () if item.key == key}
    return next(iter(values)) if len(values) == 1 else None


def _source_key(document: types.Document) -> str | None:
    key = f"{_metadata(document, 'locale')}/{_metadata(document, 'article_id')}"
    return key if re.fullmatch(r"[a-z]{2}-[a-z]{2}/[1-9][0-9]*", key) else None


def load_inventory(client: genai.Client, store: str) -> dict[str, list[types.Document]]:
    inventory: dict[str, list[types.Document]] = {}
    try:
        for document in client.file_search_stores.documents.list(parent=store):
            key = _source_key(document)
            if not key or not _resource(document.name, f"{store}/documents/"):
                raise SyncError("The store inventory contains an unidentified document.")
            inventory.setdefault(key, []).append(document)
    except errors.APIError as exc:
        raise SyncError(f"Could not complete the store inventory (HTTP {exc.code}).", exc.code) from None
    except _TRANSPORT_ERRORS:
        raise SyncError("Could not complete the store inventory.") from None
    return inventory


def load_deployment_inventory(client: genai.Client, manifest: SyncManifest) -> dict[str, list[types.Document]]:
    """Verify every remote document against the manifest while its lock is held."""
    inventory = load_inventory(client, manifest.store)
    confirmed = manifest.state["confirmed"]
    pending = manifest.state["pending"]
    attempt_keys = {entry["attempt_id"]: key for key, entry in pending.items()}
    seen_names = set()
    confirmed_keys = set()
    pending_documents = {}
    active = types.DocumentState.STATE_ACTIVE

    for key, documents in inventory.items():
        for document in documents:
            name = document.name
            attempt = _metadata(document, "upload_attempt_id")
            attempt_key = attempt_keys.get(attempt)
            if name in seen_names or attempt_key not in (None, key):
                raise SyncError("Store/manifest pairing has ambiguous document identities.")
            seen_names.add(name)
            if key in confirmed and name == confirmed[key]["document_name"]:
                if document.state != active or attempt_key is not None:
                    raise SyncError("Store/manifest pairing cannot verify a confirmed document.")
                confirmed_keys.add(key)
            elif (attempt_key == key and key not in pending_documents
                  and pending[key].get("replacement_document_name") in (None, name)):
                pending_documents[key] = document
            else:
                raise SyncError("Store/manifest pairing contains an untracked or ambiguous document.")

    for key in confirmed.keys() - confirmed_keys:
        replacement = pending_documents.get(key)
        if (pending.get(key, {}).get("phase") != "retirement_prepared"
                or replacement is None or replacement.state != active):
            raise SyncError("Store/manifest pairing is missing a confirmed document.")
    return inventory


def classify_article(documents: list[types.Document], confirmed: dict | None, digest: str) -> str:
    if not documents and confirmed is None:
        return "new"
    if (confirmed is None or len(documents) != 1 or documents[0].name != confirmed["document_name"]
            or documents[0].state != types.DocumentState.STATE_ACTIVE):
        return "unresolved"
    return "skipped" if confirmed["content_hash"] == digest else "changed"


@dataclass
class SyncOutcome:
    outcome: str
    reason: str | None = None
    status_code: int | None = None
    upload: indexing.IndexingResult | None = None
    stop: bool = False


def sync_article(
    client: genai.Client, manifest: SyncManifest, inventory: dict[str, list[types.Document]],
    article: SourceArticle, path: Path, *, allow_replacement: bool = False,
) -> SyncOutcome:
    key = f"{article.locale}/{article.article_id}"
    try:
        snapshot = path.read_bytes()
        header, body = _markdown_parts(snapshot)
        digest = _hash_fields(header, body)
        if (f'{header["Locale"]}/{header["Article ID"]}' != key
                or json.loads(header["Title"]) != article.title or header["Article URL"] != article.canonical_url
                or header["Updated at"] != article.updated_at):
            return SyncOutcome("failed", "Saved Markdown does not match the source article.")
    except (OSError, ValueError, KeyError):
        return SyncOutcome("failed", "Could not read the saved article for comparison.")

    entry = manifest.state["pending"].get(key)
    if entry:
        try:
            target = _recovery_document(client, inventory, entry)
        except SyncError as exc:
            return SyncOutcome("unresolved", str(exc), exc.status_code)
        except errors.APIError as exc:
            return SyncOutcome("unresolved", f"Could not read the saved upload operation (HTTP {exc.code}).", exc.code)
        except _TRANSPORT_ERRORS:
            return SyncOutcome("unresolved", "Could not read the saved upload operation.")
        if not target:
            return SyncOutcome("unresolved", "An earlier upload has no unique verified attempt match.")
        entry = {**entry, "replacement_document_name": target}
        recovered = _finish(client, manifest, inventory, key, entry, allow_replacement)
        if recovered.outcome not in ("added", "updated") or entry["target_hash"] == digest:
            return recovered
        inventory = load_inventory(client, manifest.store)

    confirmed = manifest.state["confirmed"].get(key)
    classification = classify_article(inventory.get(key, []), confirmed, digest)
    if classification == "unresolved":
        return SyncOutcome("unresolved", "Provider inventory and confirmed baseline do not establish article content.")
    if classification == "skipped":
        return SyncOutcome("skipped")
    if classification == "changed" and not allow_replacement:
        return SyncOutcome("unresolved", "Replacement requires explicit authorization.")
    prior = confirmed["document_name"] if confirmed else None
    return _submit(client, manifest, inventory, article, path, key, digest, snapshot, prior, allow_replacement)


def _recovery_document(client, inventory, entry) -> str | None:
    matches = [doc.name for group in inventory.values() for doc in group
               if _metadata(doc, "upload_attempt_id") == entry["attempt_id"]]
    known = entry.get("replacement_document_name")
    if matches:
        return matches[0] if len(matches) == 1 and known in (None, matches[0]) else None
    if known:
        return known
    if entry.get("operation_name"):
        operation = client.operations.get(types.UploadToFileSearchStoreOperation(name=entry["operation_name"]))
        if operation.error:
            raise SyncError("The saved Gemini operation reported a failure.", indexing.operation_error_status(operation.error))
        if operation.done and operation.response:
            return operation.response.document_name
    return None


def _save_pending(manifest: SyncManifest, key: str, entry: dict) -> None:
    manifest.publish({**manifest.state, "pending": {**manifest.state["pending"], key: entry}})


def _commit(manifest: SyncManifest, key: str, entry: dict) -> None:
    pending = dict(manifest.state["pending"])
    del pending[key]
    confirmed = {**manifest.state["confirmed"], key: {
        "content_hash": entry["target_hash"], "document_name": entry["replacement_document_name"],
    }}
    manifest.publish({**manifest.state, "confirmed": confirmed, "pending": pending})


def _submit(client, manifest, inventory, article, path, key, digest, snapshot, prior, allow_replacement) -> SyncOutcome:
    entry = {"target_hash": digest, "attempt_id": uuid4().hex, "phase": "upload_prepared"}
    if prior:
        entry["prior_document_name"] = prior
    _save_pending(manifest, key, entry.copy())

    def remember_operation(name: str) -> None:
        entry["operation_name"] = name
        _save_pending(manifest, key, entry.copy())

    upload = indexing.upload_document(
        client, manifest.store, article, path, attempt_id=entry["attempt_id"],
        markdown_bytes=snapshot, on_reference=remember_operation,
    )
    if upload.operation_name:
        entry["operation_name"] = upload.operation_name
    if upload.document_name:
        entry["replacement_document_name"] = upload.document_name
    try:
        _save_pending(manifest, key, entry.copy())
    except SyncError as exc:
        return SyncOutcome("failed", str(exc), upload=upload, stop=True)
    if upload.outcome != "indexed":
        return SyncOutcome(upload.outcome, upload.reason, upload.status_code, upload)
    result = _finish(client, manifest, inventory, key, entry, allow_replacement)
    result.upload = upload
    return result


def _has_document(inventory: dict[str, list[types.Document]], name: str) -> bool:
    return any(document.name == name for documents in inventory.values() for document in documents)


def _finish(client, manifest, inventory, key, entry, allow_replacement) -> SyncOutcome:
    documents = client.file_search_stores.documents
    target = entry.get("replacement_document_name")
    prior = entry.get("prior_document_name")
    if not _resource(target, f"{manifest.store}/documents/") or target == prior:
        return SyncOutcome("unresolved", "The replacement document identity could not be verified.")
    if any(document.name not in (target, prior) for document in inventory.get(key, [])):
        return SyncOutcome("unresolved", "The store contains another version with ambiguous provenance.")
    try:
        replacement = documents.get(name=target)
        if (replacement.name != target or replacement.state != types.DocumentState.STATE_ACTIVE
                or _source_key(replacement) != key or _metadata(replacement, "upload_attempt_id") != entry["attempt_id"]):
            return SyncOutcome("unresolved", "The uploaded version is not confirmed active for this attempt.")
        if prior:
            if _has_document(inventory, prior):
                if not allow_replacement:
                    return SyncOutcome("unresolved", "Retirement requires explicit authorization.")
                old = documents.get(name=prior)
                if old.name != prior or _source_key(old) != key:
                    return SyncOutcome("unresolved", "The prior document no longer matches the article.")
                entry = {**entry, "phase": "retirement_prepared"}
                _save_pending(manifest, key, entry)
                documents.delete(name=prior)
                if _has_document(load_inventory(client, manifest.store), prior):
                    return SyncOutcome("unresolved", "The prior document is still present after retirement.")
            elif entry["phase"] != "retirement_prepared":
                return SyncOutcome("unresolved", "The prior document disappeared before retirement was recorded.")
        _commit(manifest, key, entry)
    except errors.APIError as exc:
        return SyncOutcome("unresolved", f"Gemini could not verify the sync transition (HTTP {exc.code}).", exc.code)
    except _TRANSPORT_ERRORS:
        return SyncOutcome("unresolved", "Gemini could not verify the sync transition.")
    except SyncError as exc:
        return SyncOutcome("failed", str(exc), exc.status_code, stop=True)
    return SyncOutcome("updated" if prior else "added")
