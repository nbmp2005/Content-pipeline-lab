import hashlib
import json
from unittest.mock import Mock

import pytest
from google.genai import errors, types

from src import incremental_sync as sync
from src import knowledge_indexing as indexing
from src.source_ingestion import SourceArticle

STORE = "fileSearchStores/test-store"
URL = "https://support.optisigns.com/hc/en-us/articles/101"


def markdown(title="Pair a screen", url=URL, body="## Pair\n\nEnter the code.\n", timestamp="2026-01-01"):
    return (
        f'Title: {json.dumps(title)}\nArticle ID: 101\nLocale: en-us\nArticle URL: {url}\n'
        f'Updated at: {timestamp}\n\n{body}'
    ).encode()


def test_hash_uses_only_stable_fields():
    expected = hashlib.sha256(b'["Pair a screen","https://support.optisigns.com/hc/en-us/articles/101","## Pair\\n\\nEnter the code.\\n"]').hexdigest()
    assert sync.content_hash(markdown()) == expected
    assert sync.content_hash(markdown(timestamp="2026-01-02")) == expected
    assert sync.content_hash(markdown(title="Other")) != expected
    assert sync.content_hash(markdown(url=URL + "-renamed")) != expected
    assert sync.content_hash(markdown(body="## Pair\n\nDifferent steps.\n")) != expected


def test_manifest_is_store_scoped_and_persists(tmp_path):
    with sync.open_manifest(tmp_path, STORE) as manifest:
        confirmed = {"en-us/101": {"content_hash": "a" * 64, "document_name": STORE + "/documents/prior"}}
        manifest.publish({**manifest.state, "confirmed": confirmed})
    with sync.open_manifest(tmp_path, STORE) as reopened:
        assert reopened.state["confirmed"] == confirmed
    with sync.open_manifest(tmp_path, "fileSearchStores/other") as other:
        assert other.state["confirmed"] == {}


@pytest.mark.parametrize("invalid", ["{", json.dumps({"version": 1, "store": "fileSearchStores/other"})])
def test_bad_manifest_is_preserved(tmp_path, invalid):
    path = tmp_path / "sync-test-store.json"
    path.write_text(invalid, encoding="utf-8")
    with pytest.raises(sync.SyncError):
        with sync.open_manifest(tmp_path, STORE):
            pytest.fail("Invalid state was accepted")
    assert path.read_text(encoding="utf-8") == invalid


def test_failed_publication_keeps_previous_file(tmp_path, monkeypatch):
    with sync.open_manifest(tmp_path, STORE) as manifest:
        manifest.publish(manifest.state)
        before = manifest.path.read_bytes()

        def fail(*args):
            raise PermissionError("fixture")

        monkeypatch.setattr("os.replace", fail)
        with pytest.raises(sync.SyncError, match="publish"):
            manifest.publish({**manifest.state, "pending": {"en-us/101": {
                "target_hash": "a" * 64, "attempt_id": "fixture", "phase": "upload_prepared",
            }}})
        assert manifest.path.read_bytes() == before
        assert manifest.state["pending"] == {}


def test_single_writer_and_release(tmp_path):
    with sync.open_manifest(tmp_path, STORE):
        with pytest.raises(sync.SyncError, match="locked"):
            with sync.open_manifest(tmp_path, STORE):
                pytest.fail("Second writer was admitted")
    with sync.open_manifest(tmp_path, STORE) as reopened:
        assert reopened.state["store"] == STORE


def document(article_id=101, suffix="prior", state="STATE_ACTIVE", attempt=None):
    metadata = {"article_id": str(article_id), "locale": "en-us"}
    if attempt is not None:
        metadata["upload_attempt_id"] = attempt
    return types.Document(name=f"{STORE}/documents/{suffix}", state=state, custom_metadata=[
        types.CustomMetadata(key=key, string_value=value) for key, value in metadata.items()
    ])


def test_inventory_classifies_unknown_existing_and_reviewed_seed():
    client = Mock()
    client.file_search_stores.documents.list.return_value = [
        document(n, f"prior-{n}") for n in range(101, 132)
    ]
    inventory = sync.load_inventory(client, STORE)
    seed = {"document_name": STORE + "/documents/prior-101", "content_hash": "a" * 64}
    assert len(inventory) == 31
    assert sync.classify_article(inventory.get("en-us/999", []), None, "a" * 64) == "new"
    assert sync.classify_article(inventory["en-us/101"], None, "a" * 64) == "unresolved"
    assert sync.classify_article(inventory["en-us/101"], seed, "a" * 64) == "skipped"
    assert sync.classify_article(inventory["en-us/101"], seed, "b" * 64) == "changed"
    assert sync.classify_article(inventory["en-us/102"], seed, "a" * 64) == "unresolved"
    assert sync.classify_article([*inventory["en-us/101"], document(suffix="extra")], seed, "a" * 64) == "unresolved"


@pytest.mark.parametrize("incomplete", [False, True])
def test_inventory_cannot_authorize_writes_if_identity_or_read_is_unknown(incomplete):
    client = Mock()

    def broken_listing():
        yield document()
        if incomplete:
            raise errors.ServerError(503, {"error": {"message": "private details"}})
        yield types.Document(name=f"{STORE}/documents/unknown", state="STATE_ACTIVE")

    client.file_search_stores.documents.list.return_value = broken_listing()
    with pytest.raises(sync.SyncError, match="inventory") as exc:
        sync.load_inventory(client, STORE)
    assert "private details" not in str(exc.value)


@pytest.fixture
def article_path(tmp_path):
    article = SourceArticle(101, "en-us", "Pair a screen", URL, "<p>Pair</p>", "2026-01-01", None, None, None)
    path = tmp_path / "en-us-101.md"
    path.write_bytes(markdown())
    return article, path


@pytest.mark.parametrize("active", [True, False])
def test_pending_snapshot_precedes_upload_and_only_active_is_committed(tmp_path, article_path, monkeypatch, active):
    article, path = article_path
    snapshot = path.read_bytes()
    client = Mock()
    with sync.open_manifest(tmp_path, STORE) as manifest:
        def upload(client, store, supplied, file, *, attempt_id, markdown_bytes, on_reference):
            pending = json.loads(manifest.path.read_text())["pending"]["en-us/101"]
            assert pending["attempt_id"] == attempt_id
            assert pending["target_hash"] == sync.content_hash(snapshot)
            assert supplied is article and file == path and markdown_bytes == snapshot
            name = STORE + "/documents/fresh"
            operation = STORE + "/upload/operations/attempt"
            on_reference(operation)
            client.file_search_stores.documents.get.return_value = document(suffix="fresh", attempt=attempt_id)
            return indexing.IndexingResult(101, "en-us", attempt_id, store,
                outcome="indexed" if active else "unresolved", operation_name=operation,
                document_name=name, reason=None if active else "waiting")

        monkeypatch.setattr(indexing, "upload_document", upload)
        result = sync.sync_article(client, manifest, {}, article, path)
        assert result is not None
        assert result.outcome == ("added" if active else "unresolved")
        assert bool(manifest.state["confirmed"]) is active
        assert bool(manifest.state["pending"]) is not active
        if not active:
            assert manifest.state["pending"]["en-us/101"]["operation_name"].endswith("/attempt")


def test_failed_pending_publication_makes_no_provider_write(tmp_path, article_path, monkeypatch):
    upload = Mock()
    monkeypatch.setattr(indexing, "upload_document", upload)
    with sync.open_manifest(tmp_path, STORE) as manifest:
        monkeypatch.setattr(manifest, "publish", Mock(side_effect=sync.SyncError("publication failed")))
        with pytest.raises(sync.SyncError, match="publication failed"):
            sync.sync_article(Mock(), manifest, {}, *article_path)
    upload.assert_not_called()


def seed_prior(manifest):
    manifest.publish({**manifest.state, "confirmed": {"en-us/101": {
        "content_hash": "a" * 64, "document_name": STORE + "/documents/prior",
    }}})


def recovery_entry(path, *, phase="upload_prepared", prior=True, replacement=True):
    entry = {"target_hash": sync.content_hash(path.read_bytes()), "attempt_id": "attempt", "phase": phase}
    if prior:
        entry["prior_document_name"] = STORE + "/documents/prior"
    if replacement:
        entry["replacement_document_name"] = STORE + "/documents/fresh"
    return entry


@pytest.mark.parametrize(
    ("confirmed", "phase", "remote", "accepted"),
    [
        (False, None, [], True),
        (True, None, [document()], True),
        (False, None, [document()], False),
        (True, None, [], False),
        (True, None, [document(state="STATE_PENDING")], False),
        (True, None, [document(), document(999, "untracked")], False),
        (True, None, [document(), document()], False),
        (True, "upload_prepared", [document(), document(suffix="fresh", attempt="attempt")], True),
        (True, "upload_prepared", [document(suffix="fresh", attempt="attempt")], False),
        (True, "retirement_prepared", [document(suffix="fresh", attempt="attempt")], True),
        (True, "retirement_prepared", [document(suffix="fresh", attempt="wrong")], False),
        (True, "retirement_prepared", [document(suffix="fresh", state="STATE_PENDING", attempt="attempt")], False),
        (False, "upload_prepared", [document(suffix="fresh", state="STATE_PENDING", attempt="attempt")], True),
        (False, "upload_prepared", [document(999, "fresh", attempt="attempt")], False),
        (False, "upload_prepared", [document(suffix="fresh", attempt="attempt"), document(suffix="extra", attempt="attempt")], False),
    ],
)
def test_deployment_pairing_accounts_for_entire_inventory(tmp_path, article_path, confirmed, phase, remote, accepted):
    client = Mock()
    documents = client.file_search_stores.documents
    documents.list.return_value = remote
    with sync.open_manifest(tmp_path, STORE) as manifest:
        if confirmed:
            seed_prior(manifest)
        if phase:
            pending = recovery_entry(article_path[1], phase=phase, prior=confirmed, replacement=confirmed)
            manifest.publish({**manifest.state, "pending": {"en-us/101": pending}})
        before = manifest.state
        if accepted:
            inventory = sync.load_deployment_inventory(client, manifest)
            assert sum(map(len, inventory.values())) == len(remote)
        else:
            with pytest.raises(sync.SyncError, match="pairing"):
                sync.load_deployment_inventory(client, manifest)
        assert manifest.state == before
    documents.delete.assert_not_called()
    client.file_search_stores.upload_to_file_search_store.assert_not_called()


def test_changed_article_without_retirement_authority_is_preserved(tmp_path, article_path, monkeypatch):
    upload = Mock()
    monkeypatch.setattr(indexing, "upload_document", upload)
    with sync.open_manifest(tmp_path, STORE) as manifest:
        seed_prior(manifest)
        result = sync.sync_article(Mock(), manifest, {"en-us/101": [document()]}, *article_path)
        assert result.outcome == "unresolved"
        assert "authorization" in result.reason
        assert not manifest.state["pending"]
    upload.assert_not_called()


@pytest.mark.parametrize("failure", [None, "inactive", "retirement", "commit"])
def test_replacement_orders_active_retirement_and_commit(tmp_path, article_path, monkeypatch, failure):
    client = Mock()
    docs = client.file_search_stores.documents
    prior = document()
    fresh = document(suffix="fresh")
    with sync.open_manifest(tmp_path, STORE) as manifest:
        seed_prior(manifest)
        def upload(client, store, article, path, *, attempt_id, **kwargs):
            nonlocal fresh
            fresh = document(suffix="fresh", attempt=attempt_id,
                             state="STATE_PENDING" if failure == "inactive" else "STATE_ACTIVE")
            docs.get.side_effect = lambda *, name: prior if name == prior.name else fresh
            return indexing.IndexingResult(101, "en-us", attempt_id, store,
                outcome="unresolved" if failure == "inactive" else "indexed", document_name=fresh.name)

        def delete(*, name):
            assert name == prior.name
            assert fresh.state == types.DocumentState.STATE_ACTIVE
            assert manifest.state["confirmed"]["en-us/101"]["document_name"] == prior.name
            assert manifest.state["pending"]["en-us/101"]["phase"] == "retirement_prepared"
            if failure == "retirement":
                raise errors.ClientError(403, {"error": {"message": "fixture"}})
            docs.list.return_value = [fresh]

        docs.delete.side_effect = delete
        monkeypatch.setattr(indexing, "upload_document", upload)
        publish = manifest.publish

        def publish_except_final(state):
            if failure == "commit" and not state["pending"]:
                raise sync.SyncError("could not publish")
            publish(state)

        monkeypatch.setattr(manifest, "publish", publish_except_final)
        result = sync.sync_article(client, manifest, {"en-us/101": [prior]}, *article_path, allow_replacement=True)
        assert result.outcome == ({None: "updated", "inactive": "unresolved", "retirement": "unresolved", "commit": "failed"}[failure])
        if failure == "inactive":
            docs.delete.assert_not_called()
        else:
            docs.delete.assert_called_once_with(name=prior.name)
        assert bool(manifest.state["pending"]) is (failure is not None)
        assert manifest.state["confirmed"]["en-us/101"]["document_name"] == (prior.name if failure else fresh.name)


@pytest.mark.parametrize("finding", ["unique", "absent", "duplicate"])
def test_restart_after_lost_upload_acknowledgment_never_resubmits(tmp_path, article_path, monkeypatch, finding):
    _, path = article_path
    upload = Mock()
    monkeypatch.setattr(indexing, "upload_document", upload)
    with sync.open_manifest(tmp_path, STORE) as manifest:
        manifest.publish({**manifest.state, "pending": {"en-us/101": recovery_entry(path, prior=False, replacement=False)}})
    fresh = document(suffix="fresh", attempt="attempt")
    matches = {"unique": [fresh], "absent": [], "duplicate": [fresh, document(suffix="duplicate", attempt="attempt")]}
    client = Mock()
    client.file_search_stores.documents.get.return_value = fresh
    with sync.open_manifest(tmp_path, STORE) as manifest:
        result = sync.sync_article(client, manifest, {"en-us/101": matches[finding]}, *article_path)
        assert result.outcome == ("added" if finding == "unique" else "unresolved")
        assert bool(manifest.state["pending"]) is (finding != "unique")
    upload.assert_not_called()


def test_restart_after_retirement_confirms_already_active_replacement(tmp_path, article_path, monkeypatch):
    _, path = article_path
    upload = Mock()
    monkeypatch.setattr(indexing, "upload_document", upload)
    with sync.open_manifest(tmp_path, STORE) as manifest:
        seed_prior(manifest)
        manifest.publish({**manifest.state, "pending": {"en-us/101": recovery_entry(path, phase="retirement_prepared")}})
    client = Mock()
    fresh = document(suffix="fresh", attempt="attempt")
    client.file_search_stores.documents.get.return_value = fresh
    with sync.open_manifest(tmp_path, STORE) as manifest:
        result = sync.sync_article(client, manifest, {"en-us/101": [fresh]}, *article_path)
        assert result.outcome == "updated"
        assert manifest.state["confirmed"]["en-us/101"]["document_name"] == fresh.name
        assert not manifest.state["pending"]
    client.file_search_stores.documents.delete.assert_not_called()
    upload.assert_not_called()


def test_saved_operation_recovers_active_document_not_visible_in_listing(tmp_path, article_path, monkeypatch):
    _, path = article_path
    upload = Mock()
    monkeypatch.setattr(indexing, "upload_document", upload)
    operation = STORE + "/upload/operations/attempt"
    pending = {**recovery_entry(path, prior=False, replacement=False), "operation_name": operation}
    with sync.open_manifest(tmp_path, STORE) as manifest:
        manifest.publish({**manifest.state, "pending": {"en-us/101": pending}})
        fresh = document(suffix="fresh", attempt="attempt")
        client = Mock()
        client.operations.get.return_value = types.UploadToFileSearchStoreOperation(
            name=operation, done=True,
            response=types.UploadToFileSearchStoreResponse(document_name=fresh.name),
        )
        client.file_search_stores.documents.get.return_value = fresh
        result = sync.sync_article(client, manifest, {}, *article_path)
        assert result.outcome == "added"
        assert manifest.state["confirmed"]["en-us/101"]["document_name"] == fresh.name
    upload.assert_not_called()


def test_saved_operation_retains_provider_wide_error_for_batch_stop(tmp_path, article_path):
    _, path = article_path
    operation = STORE + "/upload/operations/attempt"
    pending = {**recovery_entry(path, prior=False, replacement=False), "operation_name": operation}
    with sync.open_manifest(tmp_path, STORE) as manifest:
        manifest.publish({**manifest.state, "pending": {"en-us/101": pending}})
        client = Mock()
        client.operations.get.return_value = types.UploadToFileSearchStoreOperation(
            name=operation, done=True, error={"code": 8, "message": "private details"},
        )
        result = sync.sync_article(client, manifest, {}, *article_path)
        assert (result.outcome, result.status_code) == ("unresolved", 429)
        assert "private details" not in (result.reason or "")
        assert manifest.state["pending"]["en-us/101"] == pending
    client.file_search_stores.upload_to_file_search_store.assert_not_called()
