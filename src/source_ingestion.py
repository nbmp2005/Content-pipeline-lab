"""Read the public OptiSigns article listing without fetching linked content."""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from time import sleep as wait
from typing import Literal

import httpx


HOST = "support.optisigns.com"
LOCALE = "en-us"
LIST_PATH = f"/api/v2/help_center/{LOCALE}/articles"
LIST_URL = f"https://{HOST}{LIST_PATH}.json?page%5Bsize%5D=100"
LIST_ROUTES = {LIST_PATH.encode(), f"{LIST_PATH}.json".encode()}
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
MAX_RETRY_WAIT = 30


@dataclass(frozen=True)
class SourceArticle:
    article_id: int
    locale: str
    title: str
    canonical_url: str
    body: str
    updated_at: str
    edited_at: str | None
    created_at: str | None
    section_id: int | None


@dataclass
class IngestionResult:
    pages_read: int = 0
    selected: int = 0
    status: Literal["complete", "limited", "incomplete"] = "complete"
    article_failures: list[str] = field(default_factory=list)
    source_error: str | None = None


class _SourceError(Exception):
    """The listing cannot continue safely."""


def ingest_articles(
    client: httpx.Client,
    on_article: Callable[[SourceArticle], None],
    *,
    limit: int | None = None,
    sleep: Callable[[float], None] = wait,
) -> IngestionResult:
    """Deliver articles in listing order and return the discovery outcome.

    The caller owns the client and any processing in on_article. A selected
    article counts against the limit before the callback runs.
    """
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("article limit must be a positive integer")

    result = IngestionResult()
    seen_articles: set[tuple[int, str]] = set()
    seen_cursors: set[str] = set()
    url = LIST_URL
    page = None

    while True:
        try:
            if page is not None:
                url = _next_page_url(page, seen_cursors)
            page = _fetch_page(client, url, sleep)
        except _SourceError as exc:
            result.status = "incomplete"
            result.source_error = str(exc)
            return result

        result.pages_read += 1
        for record in page["articles"]:
            article_id = record.get("id") if isinstance(record, dict) else None
            locale = record.get("locale") if isinstance(record, dict) else None
            if isinstance(locale, str) and locale.strip() and locale != LOCALE:
                continue
            if type(article_id) is int and (article_id, LOCALE) in seen_articles:
                continue

            try:
                article = _parse_article(record)
            except ValueError as exc:
                identity = str(article_id) if type(article_id) is int else "unknown ID"
                result.article_failures.append(f"Article {identity}: {exc}")
                continue

            seen_articles.add((article.article_id, article.locale))
            result.selected += 1
            on_article(article)
            if result.selected == limit:
                result.status = "limited"
                return result

        if not page["meta"]["has_more"]:
            return result


def _fetch_page(client: httpx.Client, url: str, sleep: Callable[[float], None]) -> dict:
    """Retry transient GET failures, then validate the page envelope."""
    for attempt in (1, 2, 3):
        retry_after = 0.0
        try:
            request = client.build_request("GET", url, timeout=10.0)
            request.headers.pop("Authorization", None)
            request.headers.pop("Cookie", None)
            response = client.send(request, follow_redirects=False, auth=None)
        except (httpx.ConnectError, httpx.TimeoutException) as exc:
            reason = f"Request failed ({type(exc).__name__})"
        except httpx.RequestError as exc:
            raise _SourceError(f"Request failed ({type(exc).__name__})") from exc
        else:
            if response.is_success:
                break

            status = response.status_code
            reason = f"HTTP {status}"
            if status not in RETRYABLE_STATUS:
                raise _SourceError(reason)
            if status in {429, 503}:
                retry_after = _retry_after_seconds(response.headers.get("Retry-After"))

        if retry_after > MAX_RETRY_WAIT:
            raise _SourceError(f"{reason}; Retry-After requests {retry_after:g}s")
        if attempt == 3:
            raise _SourceError(f"{reason} after {attempt} attempts")
        sleep(max(attempt, retry_after))

    try:
        page = response.json()
    except ValueError as exc:
        raise _SourceError("Invalid JSON in the article-list response") from exc
    if not isinstance(page, dict) or not isinstance(page.get("articles"), list):
        raise _SourceError("Article-list response must contain an articles array")
    meta = page.get("meta")
    if not isinstance(meta, dict) or not isinstance(meta.get("has_more"), bool):
        raise _SourceError("Article-list response must contain boolean meta.has_more")
    return page


def _retry_after_seconds(header: str | None) -> float:
    if not header:
        return 0.0
    value = header.strip()
    if value.isascii() and value.isdecimal():
        return float(value)
    try:
        retry_at = parsedate_to_datetime(value)
    except (ValueError, OverflowError):
        return 0.0
    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=timezone.utc)
    return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())


def _next_page_url(page: dict, seen_cursors: set[str]) -> str:
    links = page.get("links")
    next_url = links.get("next") if isinstance(links, dict) else None
    try:
        url = _optisigns_url(next_url)
    except ValueError as exc:
        raise _SourceError("Missing or untrusted next cursor URL") from exc

    if (
        url.scheme != "https"
        or url.raw_path.partition(b"?")[0] not in LIST_ROUTES
        or url.fragment
    ):
        raise _SourceError("Untrusted next cursor route")

    cursors = url.params.get_list("page[after]")
    if len(cursors) != 1 or not cursors[0].strip():
        raise _SourceError("Next URL must contain one non-empty cursor")
    cursor = cursors[0]
    if cursor in seen_cursors:
        raise _SourceError("Article listing returned a repeated cursor")
    seen_cursors.add(cursor)
    return next_url


def _optisigns_url(value: object) -> httpx.URL:
    if not isinstance(value, str) or not value or any(char.isspace() for char in value):
        raise ValueError("Expected an absolute OptiSigns URL")
    try:
        url = httpx.URL(value)
    except httpx.InvalidURL as exc:
        raise ValueError("Invalid OptiSigns URL") from exc
    if (
        url.scheme not in {"http", "https"}
        or url.host != HOST
        or url.userinfo
        or url.port is not None
    ):
        raise ValueError("Expected a public OptiSigns URL")
    return url


def _parse_article(record: object) -> SourceArticle:
    if not isinstance(record, dict):
        raise ValueError("article record must be an object")
    article_id = record.get("id")
    if type(article_id) is not int or article_id < 1:
        raise ValueError("id must be a positive integer")
    if record.get("locale") != LOCALE:
        raise ValueError("locale must be en-us")

    title = record.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be a non-empty string")
    body = record.get("body")
    if not isinstance(body, str) or not body.strip():
        raise ValueError("body must be a non-empty HTML string")

    canonical_url = record.get("html_url")
    try:
        url = _optisigns_url(canonical_url)
    except ValueError as exc:
        raise ValueError("html_url must be an absolute public OptiSigns article URL") from exc
    if not url.path.startswith(f"/hc/{LOCALE}/articles/") or not url.path.rsplit("/", 1)[-1]:
        raise ValueError("html_url must identify a public en-us article")

    section_id = record.get("section_id")
    if section_id is not None and (type(section_id) is not int or section_id < 1):
        raise ValueError("section_id must be a positive integer when supplied")

    updated_at = _source_timestamp(record.get("updated_at"), "updated_at")
    edited_at = record.get("edited_at")
    created_at = record.get("created_at")
    return SourceArticle(
        article_id=article_id,
        locale=LOCALE,
        title=title,
        canonical_url=canonical_url,
        body=body,
        updated_at=updated_at,
        edited_at=_source_timestamp(edited_at, "edited_at") if edited_at is not None else None,
        created_at=_source_timestamp(created_at, "created_at") if created_at is not None else None,
        section_id=section_id,
    )


def _source_timestamp(value: object, name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be an ISO 8601 timestamp with a time zone")
    try:
        timestamp = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an ISO 8601 timestamp with a time zone") from exc
    if timestamp.tzinfo is None:
        raise ValueError(f"{name} must include a time zone")
    return value
