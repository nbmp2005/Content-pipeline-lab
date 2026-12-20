"""Convert a validated article to Markdown and publish it independently."""

import json
import os
import re
from contextlib import suppress
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup, ParserRejectedMarkup, Tag
from markdownify import MarkdownConverter

from src.source_ingestion import LOCALE, SourceArticle


CHROME = (
    'nav, [role="navigation"], .article-navigation, .cookie-banner, .advertisement, '
    'script, style, template, noscript, object, embed'
)
WEB_SCHEMES = {"http", "https"}
LINK_SCHEMES = WEB_SCHEMES | {"mailto", "tel"}
HTML_SENSITIVE = str.maketrans({"<": r"\u003c", ">": r"\u003e", "&": r"\u0026"})


class NormalizationError(ValueError):
    """An article has missing metadata or no usable Markdown."""


class _ArticleMarkdownConverter(MarkdownConverter):
    def convert_pre(self, element: Tag, text: str, parent_tags: set[str]) -> str:
        # Read the original preformatted text before the converter can trim it.
        code = element.get_text()
        if not code:
            return ""
        backtick = "`"
        longest_run = max((len(run) for run in re.findall(backtick + "+", code)), default=0)
        fence = backtick * max(3, longest_run + 1)
        ending = "" if code.endswith("\n") else "\n"
        return f"\n\n{fence}\n{code}{ending}{fence}\n\n"


def normalize_article(article: SourceArticle) -> str:
    """Return deterministic Markdown, or raise NormalizationError."""
    _article_filename(article)
    if not isinstance(article.title, str) or not article.title.strip():
        raise NormalizationError("Missing article title")
    canonical = _resolve_link("", article.canonical_url, WEB_SCHEMES)
    if canonical is None or any(char.isspace() for char in canonical):
        raise NormalizationError("Missing or invalid canonical article URL")
    if not isinstance(article.updated_at, str) or not article.updated_at.strip():
        raise NormalizationError("Missing updated_at source timestamp")
    if not isinstance(article.body, str) or not article.body.strip():
        raise NormalizationError("Article body has no usable content")

    html = article.body.replace("\r\n", "\n").replace("\r", "\n")
    try:
        soup = BeautifulSoup(html, "html.parser")
    except ParserRejectedMarkup as exc:
        raise NormalizationError("Could not parse article HTML") from exc
    for element in soup.select(CHROME):
        element.decompose()

    for frame in soup.find_all("iframe"):
        destination = _resolve_link(article.canonical_url, frame.get("src"), WEB_SCHEMES)
        if destination is None:
            frame.decompose()
            continue
        link = soup.new_tag("a", href=destination)
        link.string = frame.get("title", "").strip() or "Embedded media"
        frame.replace_with(link)

    for link in soup.find_all("a", href=True):
        destination = _resolve_link(article.canonical_url, link["href"], LINK_SCHEMES)
        if destination is None:
            del link["href"]
        else:
            link["href"] = _markdown_destination(destination)
    for image in soup.find_all("img"):
        destination = _resolve_link(article.canonical_url, image.get("src"), WEB_SCHEMES)
        if destination is None:
            image.replace_with(image.get("alt", ""))
        else:
            image["src"] = _markdown_destination(destination)

    if not soup.get_text(strip=True) and not soup.find("img"):
        raise NormalizationError("Article body has no usable content after cleanup")
    converter = _ArticleMarkdownConverter(heading_style="ATX", escape_misc=True)
    try:
        body = converter.convert_soup(soup)
    except (ValueError, RecursionError) as exc:
        raise NormalizationError("Could not convert article HTML to Markdown") from exc
    body = body.strip("\n")
    if not body.strip():
        raise NormalizationError("Article body has no usable Markdown content")

    metadata = [
        f"Title: {json.dumps(article.title, ensure_ascii=False).translate(HTML_SENSITIVE)}",
        f"Article ID: {article.article_id}",
        f"Locale: {article.locale}",
        f"Article URL: {article.canonical_url}",
        f"Updated at: {article.updated_at}",
    ]
    for label, value in (
        ("Edited at", article.edited_at),
        ("Created at", article.created_at),
        ("Section ID", article.section_id),
    ):
        if value is not None:
            metadata.append(f"{label}: {value}")

    markdown = "\n".join(metadata) + "\n\n" + body + "\n"
    try:
        markdown.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise NormalizationError("Article content or metadata is not valid UTF-8 text") from exc
    return markdown


def save_markdown(article: SourceArticle, markdown: str, output_dir: Path) -> Path:
    """Publish Markdown in an existing output directory, propagating OSError."""
    destination = output_dir / _article_filename(article)
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=output_dir, suffix=".tmp", delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(markdown)
        os.replace(temporary_path, destination)
        temporary_path = None
    finally:
        if temporary_path is not None:
            with suppress(OSError):
                temporary_path.unlink(missing_ok=True)
    return destination


def _article_filename(article: SourceArticle) -> str:
    if article.locale != LOCALE or type(article.article_id) is not int or article.article_id < 1:
        raise NormalizationError("Expected an en-us article with a positive source ID")
    return f"{article.locale}-{article.article_id}.md"


def _resolve_link(base: str, target: object, allowed_schemes: set[str]) -> str | None:
    if not isinstance(target, str) or not target.strip():
        return None
    target = target.strip()
    if "\\" in target or any(ord(char) < 32 or ord(char) == 127 for char in target):
        return None
    try:
        destination = urljoin(base, target)
        parsed = urlsplit(destination)
    except ValueError:
        return None
    if parsed.scheme not in allowed_schemes:
        return None
    if parsed.scheme in WEB_SCHEMES and (
        not parsed.hostname or parsed.username is not None or parsed.password is not None
    ):
        return None
    return destination


def _markdown_destination(url: str) -> str:
    # Markdown destinations need escaping without changing the resolved URL.
    return (
        url.replace(" ", "%20")
        .replace("<", "%3C")
        .replace(">", "%3E")
        .replace("(", r"\(")
        .replace(")", r"\)")
    )
