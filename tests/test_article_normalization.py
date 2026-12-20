import json
import os
from dataclasses import replace
from pathlib import Path

import pytest

from src.article_normalization import NormalizationError, normalize_article, save_markdown
from src.source_ingestion import SourceArticle


@pytest.fixture
def article():
    body = (Path(__file__).parent / "fixtures" / "article-content.html").read_text(encoding="utf-8")
    return SourceArticle(
        article_id=101,
        locale="en-us",
        title='Pair a "screen" – café\nnext line',
        canonical_url="https://support.optisigns.com/hc/en-us/articles/101",
        body=body,
        updated_at="2026-01-22T12:00:00+00:00",
        edited_at="2026-01-22T09:00:00Z",
        created_at="2026-01-01T08:30:00Z",
        section_id=45,
    )


def test_preserves_article_structure_and_cleans_only_chrome(article):
    markdown = normalize_article(article)

    for content in (
        "## Connect a screen",
        "### Before you start",
        "1. Open the player.",
        "Check the connection.",
        "2. Enter the pairing code.",
        "| Setting | Value |\n| --- | --- |",
        r"| Mode \| Display | On |",
        "Keep this setup tip.",
        r"Example text \<script\> remains readable.",
    ):
        assert content in markdown
    assert "REMOVE" not in markdown

    code = "\n".join(["", "  if paired:", '      print("Ready")' + "  ", "  ```"])
    fence = "````"
    assert f"{fence}\n{code}\n{fence}\n" in markdown


def test_links_keep_their_destinations_from_a_local_file(article):
    markdown = normalize_article(article)

    assert (
        "[More help](https://support.optisigns.com/hc/en-us/articles/102?mode=quick&lang=en#check)"
        in markdown
    )
    assert f"[Jump to pairing]({article.canonical_url}#connect-screen)" in markdown
    assert "[Download the player](https://www.optisigns.com/download)" in markdown
    assert "[Contact support](mailto:support@example.com)" in markdown
    assert "Keep this label" in markdown
    assert "javascript:" not in markdown


def test_relative_link_with_space_and_unpaired_parenthesis_stays_clickable(article):
    article = replace(article, body='<p><a href="Guide (legacy#tips">Guide</a></p>')

    markdown = normalize_article(article)

    assert (
        r"[Guide](https://support.optisigns.com/hc/en-us/articles/Guide%20\(legacy#tips)"
        in markdown
    )


def test_embedded_media_is_kept_as_a_link_without_active_markup(article):
    article = replace(
        article,
        body='<iframe src="https://www.youtube.com/embed/example" title="Pairing demo"></iframe>',
    )

    markdown = normalize_article(article)

    assert "[Pairing demo](https://www.youtube.com/embed/example)" in markdown
    assert "<iframe" not in markdown


def test_metadata_names_and_bytes_are_deterministic(article, tmp_path):
    second = replace(article, article_id=102, edited_at=None, created_at=None, section_id=None)
    first_path = save_markdown(article, normalize_article(article), tmp_path)
    second_path = save_markdown(second, normalize_article(second), tmp_path)

    assert (first_path.name, second_path.name) == ("en-us-101.md", "en-us-102.md")
    first = first_path.read_bytes()
    text = first.decode("utf-8")
    metadata, body = text.split("\n\n", 1)
    assert metadata.splitlines() == [
        "Title: " + json.dumps(article.title, ensure_ascii=False),
        "Article ID: 101",
        "Locale: en-us",
        f"Article URL: {article.canonical_url}",
        f"Updated at: {article.updated_at}",
        f"Edited at: {article.edited_at}",
        f"Created at: {article.created_at}",
        f"Section ID: {article.section_id}",
    ]
    assert body.startswith("## Connect a screen")
    assert b"\r" not in first and not first.startswith(b"\xef\xbb\xbf")
    assert first.endswith(b"\n") and not first.endswith(b"\n\n")
    second_metadata = second_path.read_text(encoding="utf-8").split("\n\n", 1)[0]
    assert "Article ID: 102\n" in second_metadata
    assert all(label not in second_metadata for label in ("Edited at:", "Created at:", "Section ID:"))

    rerun = replace(article, body=article.body.replace("\n", "\r\n"))
    assert save_markdown(rerun, normalize_article(rerun), tmp_path) == first_path
    assert first_path.read_bytes() == first
    assert sorted(path.name for path in tmp_path.iterdir()) == ["en-us-101.md", "en-us-102.md"]


def test_title_markup_is_serialized_as_inert_text_with_original_value(article):
    article = replace(article, title="Pair <script>example</script> & watch")

    title_line = normalize_article(article).splitlines()[0].removeprefix("Title: ")

    assert json.loads(title_line) == article.title
    assert "<script>" not in title_line


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        ({"body": " \n"}, "content"),
        ({"body": "<nav>Menu only</nav><script>active</script>"}, "content"),
        ({"body": "<p>  </p>"}, "content"),
        ({"title": ""}, "title"),
        ({"canonical_url": ""}, "URL"),
        ({"updated_at": ""}, "updated_at"),
    ],
)
def test_normalization_errors_are_distinct_from_storage_errors(article, changes, reason):
    with pytest.raises(NormalizationError, match=reason):
        normalize_article(replace(article, **changes))


@pytest.mark.parametrize(
    "body",
    [
        "<div>" * 1500 + "Deeply nested text" + "</div>" * 1500,
        '<table><tr><td colspan="' + "9" * 5000 + '">Cell</td></tr></table>',
    ],
)
def test_converter_errors_are_reported_as_normalization_failures(article, body):
    with pytest.raises(NormalizationError, match="convert"):
        normalize_article(replace(article, body=body))


def test_replace_failure_keeps_previous_file_and_cleans_temp(article, tmp_path, monkeypatch):
    original_path = save_markdown(article, normalize_article(article), tmp_path)
    assert original_path.is_file()
    original = original_path.read_bytes()
    changed = replace(article, body="<p>New pairing instructions.</p>")
    markdown = normalize_article(changed)

    def fail_replace(source, destination):
        assert source.parent == destination.parent == tmp_path
        assert source.read_bytes() == markdown.encode("utf-8")
        assert destination == original_path
        raise PermissionError("synthetic file lock")

    monkeypatch.setattr(os, "replace", fail_replace)
    with pytest.raises(PermissionError, match="synthetic file lock"):
        save_markdown(changed, markdown, tmp_path)

    assert original_path.read_bytes() == original
    assert list(tmp_path.iterdir()) == [original_path]


def test_missing_output_directory_is_a_write_failure(article, tmp_path):
    markdown = normalize_article(article)
    with pytest.raises(FileNotFoundError):
        save_markdown(article, markdown, tmp_path / "missing")
    assert not list(tmp_path.iterdir())
