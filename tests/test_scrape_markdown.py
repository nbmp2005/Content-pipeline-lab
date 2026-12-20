import json
import os
from pathlib import Path

import httpx
import pytest

from main import main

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
