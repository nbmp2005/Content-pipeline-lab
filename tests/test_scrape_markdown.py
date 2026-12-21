import json
import os
from pathlib import Path
from unittest.mock import MagicMock, Mock

import httpx
import pytest
from google.genai import errors, types

import main as pipeline
from main import main
from src import incremental_sync as sync
from src import knowledge_indexing as indexing
from src.article_normalization import normalize_article
from src.source_ingestion import SourceArticle

START = (
    "https://support.optisigns.com/api/v2/help_center/en-us/"
    "articles.json?page%5Bsize%5D=100"
)


@pytest.fixture
def pages():
    fixture = Path(__file__).parent / "fixtures" / "zendesk-pages.json"
    return json.loads(fixture.read_text(encoding="utf-8"))


def mock_listing(*replies):
    expected = iter(replies)
    requested = []

    def handle(request):
        requested.append(str(request.url))
        url, reply = next(expected)
        assert request.method == "GET"
        assert str(request.url) == url
        assert "Authorization" not in request.headers
        assert "Cookie" not in request.headers
        return reply if isinstance(reply, httpx.Response) else httpx.Response(200, json=reply)

    return httpx.MockTransport(handle), requested


def test_full_run_saves_unique_english_articles_and_reports_success(
    pages, tmp_path, monkeypatch, capsys
):
    second = pages["initial"]["links"]["next"]
    terminal = pages["second"]["links"]["next"]
    transport, requested = mock_listing(
        (START, pages["initial"]), (second, pages["second"]), (terminal, pages["terminal"])
    )
    monkeypatch.chdir(tmp_path)

    exit_status = main([], transport=transport)

    assert exit_status == 0
    assert requested == [START, second, terminal]
    destination = tmp_path / "data" / "articles"
    assert sorted(p.name for p in destination.iterdir()) == ["en-us-101.md", "en-us-102.md"]
    markdown = (destination / "en-us-101.md").read_text(encoding="utf-8")
    assert "Article URL: https://support.optisigns.com/hc/en-us/articles/101\n" in markdown
    assert "## Pair\n\nEnter the pairing code." in markdown
    second_markdown = (destination / "en-us-102.md").read_text(encoding="utf-8")
    assert 'Title: "Pair a screen"' in second_markdown
    out, err = capsys.readouterr()
    assert out.strip() == (
        "Discovery: complete | Pages: 3 | Selected: 2 | Saved: 2 | "
        "Failed: 0 | Source errors: 0 | Exit: 0"
    )
    assert err == ""


def test_capped_run_stops_discovery_and_leaves_existing_unrelated_files(pages, tmp_path, capsys):
    existing = tmp_path / "en-us-999.md"
    existing.write_text("Earlier output", encoding="utf-8")
    transport, requested = mock_listing((START, pages["initial"]))

    status = main(["--article-limit", "1", "--output-dir", str(tmp_path)], transport=transport)

    assert status == 0
    assert requested == [START]
    assert sorted(f.name for f in tmp_path.iterdir()) == ["en-us-101.md", "en-us-999.md"]
    assert existing.read_text(encoding="utf-8") == "Earlier output"
    out, err = capsys.readouterr()
    assert out.strip() == (
        "Discovery: limited | Pages: 1 | Selected: 1 | Saved: 1 | "
        "Failed: 0 | Source errors: 0 | Exit: 0"
    )
    assert not err


@pytest.mark.parametrize("limit", ["0", "-1", "1.5", "abc"])
def test_invalid_limit_exits_two_without_contacting_source(limit, tmp_path, capsys):
    transport, requested = mock_listing()
    destination = tmp_path / "not-created"

    with pytest.raises(SystemExit) as exit_info:
        main(["--article-limit", limit, "--output-dir", str(destination)], transport=transport)

    assert exit_info.value.code == 2
    assert requested == []
    assert not destination.exists()
    assert "positive integer" in capsys.readouterr().err


def test_output_file_is_an_invalid_directory_argument(tmp_path, capsys):
    transport, requested = mock_listing()
    path = tmp_path / "not-a-directory"
    path.write_text("Keep me", encoding="utf-8")

    with pytest.raises(SystemExit) as exit_info:
        main(["--output-dir", str(path)], transport=transport)

    assert exit_info.value.code == 2
    assert requested == []
    assert path.read_text(encoding="utf-8") == "Keep me"
    assert "--output-dir" in capsys.readouterr().err


def test_partial_batch_counts_and_reports_each_failure_stage(
    pages, tmp_path, monkeypatch, capsys
):
    example = pages["initial"]["articles"][0]
    bad_metadata = dict(example, id=103, updated_at=None)
    bad_content = dict(example, id=104, body="<nav>PRIVATE FIXTURE BODY</nav>")
    bad_write = dict(example, id=105, html_url="https://support.optisigns.com/hc/en-us/articles/105")
    out_of_limit = dict(example, id=106)
    page = {
        **pages["initial"],
        "articles": [bad_metadata, bad_content, bad_write, example, out_of_limit],
    }
    transport, requested = mock_listing((START, page))
    original = tmp_path / "en-us-105.md"
    original.write_text("Prior publication", encoding="utf-8")
    replace_file = os.replace

    def replace_except_locked_article(source, destination):
        if Path(destination) == original:
            raise PermissionError("synthetic file lock")
        replace_file(source, destination)

    monkeypatch.setattr(os, "replace", replace_except_locked_article)

    status = main(["--article-limit", "3", "--output-dir", str(tmp_path)], transport=transport)

    assert status == 1
    assert requested == [START]
    assert sorted(f.name for f in tmp_path.iterdir()) == ["en-us-101.md", "en-us-105.md"]
    assert original.read_text(encoding="utf-8") == "Prior publication"
    out, err = capsys.readouterr()
    assert out.strip() == (
        "Discovery: limited | Pages: 1 | Selected: 3 | Saved: 1 | "
        "Failed: 3 | Source errors: 0 | Exit: 1"
    )
    assert "Validation failure: Article 103: updated_at" in err
    assert "Normalization failure for en-us/104:" in err
    assert "Write failure for en-us/105: synthetic file lock" in err
    assert "PRIVATE FIXTURE BODY" not in err + out


def test_later_source_error_keeps_saved_output_and_reports_incomplete(pages, tmp_path, capsys):
    second = pages["initial"]["links"]["next"]
    transport, requested = mock_listing(
        (START, pages["initial"]), (second, httpx.Response(401))
    )

    status = main(["--output-dir", str(tmp_path)], transport=transport)

    assert status == 1
    assert requested == [START, second]
    assert sorted(f.name for f in tmp_path.iterdir()) == ["en-us-101.md"]
    out, err = capsys.readouterr()
    assert out.strip() == (
        "Discovery: incomplete | Pages: 1 | Selected: 1 | Saved: 1 | "
        "Failed: 0 | Source errors: 1 | Exit: 1"
    )
    assert "Source failure: HTTP 401" in err
    assert "page%5Bafter%5D" not in err + out


@pytest.fixture
def gemini(monkeypatch):
    client = MagicMock()
    client.__enter__.return_value = client
    setup = Mock(return_value=indexing.GeminiConfig("dummy-key"))
    resolve = Mock(return_value="fileSearchStores/test-store")

    def indexed(client, store, article, path):
        assert path.is_file()
        return indexing.IndexingResult(
            article.article_id, article.locale, "fake-attempt", store,
            outcome="indexed", chunk_count=0,
        )

    upload = Mock(side_effect=indexed)
    monkeypatch.setattr(indexing, "load_gemini_config", setup)
    monkeypatch.setattr(indexing, "open_gemini_client", Mock(return_value=client))
    monkeypatch.setattr(indexing, "resolve_store", resolve)
    monkeypatch.setattr(indexing, "upload_document", upload)
    return setup, resolve, upload


def test_scrape_only_never_loads_gemini_config(pages, tmp_path, gemini):
    transport, _ = mock_listing((START, pages["initial"]))

    assert main(["--article-limit", "1", "--output-dir", str(tmp_path)], transport=transport) == 0
    for mock in gemini:
        mock.assert_not_called()


def test_index_fails_before_source_work_for_invalid_configuration(tmp_path, capsys, gemini):
    config, resolve, upload = gemini
    config.side_effect = indexing.GeminiSetupError("Set GEMINI_API_KEY in the environment.")
    transport, requested = mock_listing()

    assert main(["--index", "--output-dir", str(tmp_path)], transport=transport) == 1
    assert requested == []
    resolve.assert_not_called()
    upload.assert_not_called()
    assert "GEMINI_API_KEY" in capsys.readouterr().err


def test_index_rejects_inaccessible_configured_store_before_scraping(tmp_path, capsys, gemini):
    config, resolve, upload = gemini
    config.return_value = indexing.GeminiConfig("dummy-key", "fileSearchStores/test-store")
    resolve.side_effect = indexing.GeminiSetupError("Gemini store lookup failed (HTTP 403).")
    transport, requested = mock_listing()

    assert main(["--index", "--output-dir", str(tmp_path)], transport=transport) == 1
    assert requested == []
    upload.assert_not_called()
    assert "HTTP 403" in capsys.readouterr().err


def test_limited_index_excludes_stale_files_and_keeps_confirmed_zero(pages, tmp_path, capsys, gemini):
    (tmp_path / "en-us-999.md").write_text("Stale", encoding="utf-8")
    transport, requested = mock_listing((START, pages["initial"]))
    _, resolve, upload = gemini

    assert main(["--index", "--article-limit", "1", "--output-dir", str(tmp_path)], transport=transport) == 0
    assert requested == [START]
    resolve.assert_called_once()
    upload.assert_called_once()
    assert upload.call_args.args[-1] == tmp_path / "en-us-101.md"
    out = capsys.readouterr().out
    assert "Store: fileSearchStores/test-store" in out
    assert "Discovery: limited | Pages: 1 | Selected: 1 | Saved: 1" in out
    assert "Indexed: 1 | Indexing failed: 0 | Unresolved: 0 | Not attempted: 0" in out
    assert "Provider chunks: 0" in out


def test_index_continues_after_write_and_document_failures(pages, tmp_path, monkeypatch, capsys, gemini):
    example = pages["initial"]["articles"][0]
    page = dict(pages["initial"], articles=[dict(example, id=n) for n in range(101, 105)])
    transport, _ = mock_listing((START, page), (page["links"]["next"], httpx.Response(401)))
    _, _, upload = gemini
    real_replace = os.replace

    def replace_except_locked(source, destination):
        if Path(destination).name == "en-us-102.md":
            raise PermissionError("fixture write failure")
        real_replace(source, destination)

    monkeypatch.setattr(os, "replace", replace_except_locked)
    upload.side_effect = [
        indexing.IndexingResult(101, "en-us", "attempt-101", "store", outcome="failed", stage="upload"),
        indexing.IndexingResult(103, "en-us", "attempt-103", "store", reason="pending"),
        indexing.IndexingResult(104, "en-us", "attempt-104", "store", outcome="indexed"),
    ]

    assert main(["--index", "--output-dir", str(tmp_path)], transport=transport) == 1
    assert [call.args[-1].name for call in upload.call_args_list] == [
        "en-us-101.md", "en-us-103.md", "en-us-104.md",
    ]
    out, err = capsys.readouterr()
    assert "Discovery: incomplete | Pages: 1 | Selected: 4 | Saved: 3 | Failed: 1" in out
    assert "Indexed: 1 | Indexing failed: 1 | Unresolved: 1 | Not attempted: 0" in out
    assert "Provider chunks: unavailable" in out
    assert "attempt-103" in err


@pytest.mark.parametrize("status_code", [401, 403, 429, 503])
def test_index_stops_writes_after_provider_wide_denial(pages, tmp_path, capsys, gemini, status_code):
    example = pages["initial"]["articles"][0]
    page = dict(pages["initial"], articles=[dict(example, id=n) for n in range(101, 104)])
    transport, _ = mock_listing((START, page))
    _, _, upload = gemini
    upload.side_effect = None
    upload.return_value = indexing.IndexingResult(
        101, "en-us", "fake-attempt", "store", outcome="failed", stage="upload",
        status_code=status_code, reason="Gemini could not serve the batch.",
    )

    status = main(["--index", "--article-limit", "3", "--output-dir", str(tmp_path)], transport=transport)

    assert status == 1
    upload.assert_called_once()
    out, err = capsys.readouterr()
    assert "Saved: 3" in out
    assert "Indexed: 0 | Indexing failed: 1 | Unresolved: 0 | Not attempted: 2" in out
    assert f"HTTP {status_code}" in err and "Gemini could not serve the batch" in err


SYNC_STORE = "fileSearchStores/test-store"


@pytest.fixture
def sync_provider(monkeypatch):
    client = MagicMock()
    client.__enter__.return_value = client
    documents = {}
    remote = client.file_search_stores.documents
    remote.list.side_effect = lambda **kwargs: list(documents.values())
    remote.get.side_effect = lambda *, name, **kwargs: documents[name]
    remote.delete.side_effect = lambda *, name: documents.pop(name)

    def put(article_id, name, attempt=None):
        metadata = {"locale": "en-us", "article_id": str(article_id)}
        if attempt:
            metadata["upload_attempt_id"] = attempt
        resource = f"{SYNC_STORE}/documents/{name}"
        documents[resource] = types.Document(name=resource, state="STATE_ACTIVE", custom_metadata=[
            types.CustomMetadata(key=key, string_value=value) for key, value in metadata.items()
        ])
        return resource

    def upload(client, store, article, path, *, attempt_id, markdown_bytes, on_reference):
        assert markdown_bytes == path.read_bytes()
        resource = put(article.article_id, f"new-{article.article_id}", attempt_id)
        return indexing.IndexingResult(article.article_id, article.locale, attempt_id, store,
            outcome="indexed", document_name=resource, chunk_count=0)

    submit = Mock(side_effect=upload)
    config = Mock(return_value=indexing.GeminiConfig("fixture", SYNC_STORE))
    monkeypatch.setattr(indexing, "load_gemini_config", config)
    monkeypatch.setattr(indexing, "open_gemini_client", Mock(return_value=client))
    monkeypatch.setattr(indexing, "resolve_store", Mock(return_value=SYNC_STORE))
    monkeypatch.setattr(indexing, "upload_document", submit)
    return config, submit, put, remote


def test_sync_requires_explicit_store_and_excludes_index(tmp_path, sync_provider, capsys):
    config, submit, _, _ = sync_provider
    config.return_value = indexing.GeminiConfig("fixture")
    transport, requested = mock_listing()
    flags = ["--output-dir", str(tmp_path)]
    with pytest.raises(SystemExit) as exc:
        main(["--index", "--sync", *flags], transport=transport)
    assert exc.value.code == 2
    assert main(["--sync", *flags], transport=transport) == 1
    assert requested == []
    submit.assert_not_called()
    assert "GEMINI_FILE_SEARCH_STORE" in capsys.readouterr().err


@pytest.fixture
def deployment_paths(tmp_path, monkeypatch):
    root = tmp_path / "data"
    root.mkdir()
    mountinfo = tmp_path / "mountinfo"
    mountinfo.write_text(f"23 22 0:18 / {root.as_posix()} rw - ext4 /dev/fixture rw\n", encoding="utf-8")
    monkeypatch.setattr(pipeline, "_DEPLOYMENT_ROOT", root, raising=False)
    monkeypatch.setattr(pipeline, "_MOUNT_INFO", mountinfo, raising=False)
    return root, mountinfo


@pytest.mark.parametrize("mode", [[], ["--index"]])
def test_deployment_requires_sync(mode, capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--deployment", *mode])
    assert exc.value.code == 2
    assert "--deployment requires --sync" in capsys.readouterr().err


@pytest.mark.parametrize("problem", ["missing-mount", "unwritable-state", "escaped-output", "escaped-state"])
def test_deployment_storage_failure_precedes_configuration(deployment_paths, problem, sync_provider, capsys):
    root, mountinfo = deployment_paths
    state, output = root / "state", root / "articles"
    if problem == "missing-mount":
        mountinfo.write_text("23 22 0:18 / / rw - ext4 /dev/fixture rw\n", encoding="utf-8")
    elif problem == "unwritable-state":
        state.write_text("this is a file", encoding="utf-8")
    elif problem == "escaped-output":
        output = root / ".." / "outside"
    else:
        state = root.parent / "outside"

    config, submit, _, remote = sync_provider
    transport, requested = mock_listing()
    flags = ["--sync", "--deployment", "--state-dir", str(state), "--output-dir", str(output)]
    assert main(flags, transport=transport) == 1
    assert requested == []
    config.assert_not_called()
    submit.assert_not_called()
    remote.list.assert_not_called()
    remote.delete.assert_not_called()
    assert not (root.parent / "outside").exists()
    out, err = capsys.readouterr()
    assert "Deployment storage failure" in err
    assert "Discovery: incomplete" in out and "Exit: 1" in out


@pytest.mark.parametrize("problem", ["untracked", "incomplete", "wrong-scope"])
def test_deployment_rejects_invalid_pair_before_discovery(deployment_paths, problem, sync_provider, capsys):
    root, _ = deployment_paths
    state = root / "state"
    _, submit, put, remote = sync_provider
    put(999, "unseen")
    if problem == "incomplete":
        original = remote.list.side_effect

        def pages(**kwargs):
            yield from original(**kwargs)
            raise errors.ServerError(503, {"error": {"message": "private inventory detail"}})

        remote.list.side_effect = pages
    elif problem == "wrong-scope":
        state.mkdir()
        resource = SYNC_STORE.split("/")[1]
        (state / f"sync-{resource}.json").write_text(
            json.dumps({"version": 1, "store": "fileSearchStores/another", "hash_scheme": "sha256-markdown-v1"}),
            encoding="utf-8",
        )

    transport, requested = mock_listing()
    flags = ["--sync", "--deployment", "--state-dir", str(state), "--output-dir", str(root / "articles")]
    assert main(flags, transport=transport) == 1
    assert requested == []
    submit.assert_not_called()
    remote.delete.assert_not_called()
    out, err = capsys.readouterr()
    assert "Exit: 1" in out and "Indexing setup failure" in err
    assert "private inventory detail" not in err


def test_sync_delta_and_unchanged_rerun(pages, tmp_path, sync_provider, capsys):
    _, submit, put, remote = sync_provider
    example = pages["initial"]["articles"][0]
    sources = [dict(example, id=n, html_url=f"https://support.optisigns.com/hc/en-us/articles/{n}")
               for n in (101, 102, 103)]
    first = sources[0]
    unchanged = SourceArticle(101, "en-us", first["title"], first["html_url"], first["body"],
        first["updated_at"], first["edited_at"], first["created_at"], first["section_id"])
    state = tmp_path / "state"
    with sync.open_manifest(state, SYNC_STORE) as manifest:
        manifest.publish({**manifest.state, "confirmed": {
            "en-us/101": {"content_hash": sync.content_hash(normalize_article(unchanged).encode()),
                          "document_name": put(101, "old-101")},
            "en-us/102": {"content_hash": "a" * 64, "document_name": put(102, "old-102")},
        }})
    (tmp_path / "en-us-999.md").write_text("stale", encoding="utf-8")
    flags = ["--sync", "--allow-replacement", "--state-dir", str(state), "--output-dir", str(tmp_path)]
    page = dict(pages["terminal"], articles=sources)
    transport, _ = mock_listing((START, page))
    assert main(flags, transport=transport) == 0
    assert [call.args[2].article_id for call in submit.call_args_list] == [102, 103]
    first_report = capsys.readouterr().out
    assert "Added: 1 | Updated: 1 | Skipped: 1 | Failed: 0" in first_report
    assert "Run: " in first_report and "Started: " in first_report and "Finished: " in first_report
    remote.delete.assert_called_once_with(name=f"{SYNC_STORE}/documents/old-102")
    submit.reset_mock()
    remote.delete.reset_mock()
    transport, _ = mock_listing((START, page))
    assert main(flags, transport=transport) == 0
    assert "Added: 0 | Updated: 0 | Skipped: 3 | Failed: 0" in capsys.readouterr().out
    submit.assert_not_called()
    remote.delete.assert_not_called()


@pytest.mark.parametrize("capped", [False, True])
def test_sync_partial_scan_keeps_unseen_entries_and_reports_provider_stop(pages, tmp_path, sync_provider, capsys, capped):
    _, submit, put, remote = sync_provider
    example = pages["initial"]["articles"][0]
    page = dict(pages["initial"], articles=[dict(example, id=n, html_url=f"{example['html_url']}-{n}") for n in (101, 102)])
    replies = [(START, page)]
    if not capped:
        replies.append((page["links"]["next"], httpx.Response(401)))
    transport, _ = mock_listing(*replies)
    state = tmp_path / "state"
    old = put(999, "unseen")
    with sync.open_manifest(state, SYNC_STORE) as manifest:
        manifest.publish({**manifest.state, "confirmed": {"en-us/999": {
            "content_hash": "a" * 64, "document_name": old,
        }}})
    submit.side_effect = lambda client, store, article, path, *, attempt_id, **kwargs: indexing.IndexingResult(
        article.article_id, article.locale, attempt_id, store, status_code=429, reason="quota")
    flags = ["--sync", "--state-dir", str(state), "--output-dir", str(tmp_path)]
    if capped:
        flags += ["--article-limit", "2"]
    assert main(flags, transport=transport) == 1
    out, err = capsys.readouterr()
    assert f"Discovery: {'limited' if capped else 'incomplete'}" in out
    assert "Unresolved: 1 | Not attempted: 1" in out
    assert "HTTP 429" in err
    submit.assert_called_once()
    remote.delete.assert_not_called()
    with sync.open_manifest(state, SYNC_STORE) as manifest:
        assert manifest.state["confirmed"]["en-us/999"]["document_name"] == old
