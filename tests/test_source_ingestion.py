import json
from datetime import datetime, timezone
from pathlib import Path

import httpx
import pytest

from src import source_ingestion
from src.source_ingestion import ingest_articles

START = (
    "https://support.optisigns.com/api/v2/help_center/en-us/"
    "articles.json?page%5Bsize%5D=100"
)


@pytest.fixture
def pages():
    path = Path(__file__).parent / "fixtures" / "zendesk-pages.json"
    return json.loads(path.read_text(encoding="utf-8"))


class MockListing:
    """One reply per expected request. Unexpected requests fail the test."""

    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []
        self.waits = []

    def handle(self, request):
        self.requests.append(str(request.url))
        assert request.method == "GET"
        assert "Authorization" not in request.headers
        assert request.extensions["timeout"] == dict.fromkeys(
            ("connect", "read", "write", "pool"), 10.0
        )
        expected_url, reply = next(self.replies)
        assert str(request.url) == expected_url
        if isinstance(reply, type) and issubclass(reply, httpx.RequestError):
            raise reply("synthetic network failure", request=request)
        if isinstance(reply, httpx.Response):
            return reply
        return httpx.Response(200, json=reply)

    def run(self, limit=None):
        articles = []
        with httpx.Client(
            transport=httpx.MockTransport(self.handle),
            follow_redirects=True,
            auth=("unneeded", "mock-password"),
            trust_env=False,
        ) as client:
            result = ingest_articles(client, articles.append, limit=limit, sleep=self.waits.append)
        return articles, result


def page_urls(pages):
    return START, pages["initial"]["links"]["next"], pages["second"]["links"]["next"]


def test_full_listing_follows_each_cursor_and_preserves_metadata(pages):
    urls = page_urls(pages)
    listing = MockListing(zip(urls, (pages["initial"], pages["second"], pages["terminal"])))

    articles, result = listing.run()

    assert [article.article_id for article in articles] == [101, 102]
    assert listing.requests == list(urls)
    assert (result.pages_read, result.selected, result.status) == (3, 2, "complete")
    assert result.article_failures == []
    assert result.source_error is None
    expected = (pages["initial"]["articles"][0], pages["second"]["articles"][1])
    for article, raw in zip(articles, expected):
        assert article.locale == raw["locale"]
        assert article.title == raw["title"]
        assert article.canonical_url == raw["html_url"]
        assert article.body == raw["body"]
        assert article.updated_at == raw["updated_at"]
        assert article.edited_at == raw.get("edited_at")
        assert article.created_at == raw.get("created_at")
        assert article.section_id == raw.get("section_id")


def test_listing_omits_credentials_from_client_headers_and_cookies(pages):
    def handle(request):
        assert "Authorization" not in request.headers
        assert "Cookie" not in request.headers
        return httpx.Response(200, json=pages["terminal"])

    with httpx.Client(
        transport=httpx.MockTransport(handle),
        headers={"Authorization": "Bearer synthetic-value"},
        cookies={"session": "synthetic-cookie"},
        trust_env=False,
    ) as client:
        result = ingest_articles(client, [].append)

    assert result.status == "complete"


@pytest.mark.parametrize("limit", [1, 2])
def test_limit_counts_distinct_valid_records_and_stops_requests(pages, limit):
    urls = page_urls(pages)
    listing = MockListing(zip(urls[:limit], (pages["initial"], pages["second"])))

    articles, result = listing.run(limit)

    assert [article.article_id for article in articles] == [101, 102][:limit]
    assert (result.selected, result.status) == (limit, "limited")
    assert result.source_error is None
    assert listing.requests == list(urls[:limit])


@pytest.mark.parametrize("limit", [0, -1, True, 1.5, "2"])
def test_invalid_limit_is_rejected_before_any_request(limit):
    listing = MockListing([])
    with pytest.raises(ValueError, match="positive integer"):
        listing.run(limit)
    assert listing.requests == []


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("id", True),
        ("locale", None),
        ("title", " "),
        ("html_url", "/hc/en-us/articles/103"),
        ("html_url", "https://example.com/hc/en-us/articles/103"),
        ("updated_at", None),
        ("updated_at", "not-a-timestamp"),
        ("updated_at", "2026-01-01T12:00:00"),
        ("body", " \n\t"),
        ("edited_at", "not-a-timestamp"),
        ("created_at", "2026-01-01"),
        ("section_id", False),
    ],
)
def test_invalid_records_report_field_and_allow_independent_articles(pages, field, value):
    invalid = dict(pages["initial"]["articles"][0], id=103)
    invalid[field] = value
    page = {"articles": [invalid, pages["initial"]["articles"][0]], "meta": {"has_more": False}}

    articles, result = MockListing([(START, page)]).run()

    assert [article.article_id for article in articles] == [101]
    assert (result.selected, result.status) == (1, "complete")
    assert len(result.article_failures) == 1
    assert field in result.article_failures[0]
    assert result.source_error is None
    if field != "id":
        assert "103" in result.article_failures[0]


def test_missing_required_field_does_not_consume_the_limit(pages):
    valid = pages["initial"]["articles"][0]
    invalid = dict(valid)
    del invalid["updated_at"]
    page = {"articles": [invalid, valid], "meta": {"has_more": False}}

    articles, result = MockListing([(START, page)]).run(limit=1)

    assert [article.article_id for article in articles] == [101]
    assert (result.selected, result.status) == (1, "limited")
    assert "updated_at" in result.article_failures[0]


@pytest.mark.parametrize(
    ("failure", "wait"),
    [
        (httpx.ConnectError, 1),
        (httpx.ReadTimeout, 1),
        (httpx.Response(500), 1),
        (httpx.Response(502), 1),
        (httpx.Response(504), 1),
        (httpx.Response(503, headers={"Retry-After": "4"}), 4),
        (httpx.Response(429, headers={"Retry-After": "7"}), 7),
        (httpx.Response(429, headers={"Retry-After": "invalid"}), 1),
    ],
)
def test_transient_failure_retries_the_same_page(pages, failure, wait):
    start, second, terminal = page_urls(pages)
    listing = MockListing(
        [
            (start, pages["initial"]),
            (second, failure),
            (second, pages["second"]),
            (terminal, pages["terminal"]),
        ]
    )

    articles, result = listing.run()

    assert [article.article_id for article in articles] == [101, 102]
    assert listing.waits == [wait]
    assert (result.pages_read, result.status, result.source_error) == (3, "complete", None)


def test_retry_after_date_uses_utc_clock(pages, monkeypatch):
    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 1, 1, tzinfo=timezone.utc)

    monkeypatch.setattr(source_ingestion, "datetime", FixedDatetime)
    throttled = httpx.Response(429, headers={"Retry-After": "Thu, 01 Jan 2026 00:00:05 GMT"})
    listing = MockListing([(START, throttled), (START, pages["terminal"])])

    _, result = listing.run()

    assert listing.waits == [5]
    assert result.status == "complete"


def test_exhausted_retries_keep_previously_delivered_articles(pages):
    start, second, _ = page_urls(pages)
    listing = MockListing(
        [
            (start, pages["initial"]),
            (second, httpx.ReadTimeout),
            (second, httpx.ReadTimeout),
            (second, httpx.ReadTimeout),
        ]
    )

    articles, result = listing.run()

    assert [article.article_id for article in articles] == [101]
    assert listing.requests == [start, second, second, second]
    assert listing.waits == [1, 2]
    assert (result.pages_read, result.selected, result.status) == (1, 1, "incomplete")
    assert "timeout" in result.source_error.lower()
    assert "page%5Bafter%5D" not in result.source_error


def test_retry_after_above_budget_stops_instead_of_retrying_early():
    listing = MockListing([(START, httpx.Response(429, headers={"Retry-After": "31"}))])

    articles, result = listing.run()

    assert not articles
    assert listing.waits == []
    assert result.status == "incomplete"
    assert "31" in result.source_error


@pytest.mark.parametrize(
    ("reply", "reason"),
    [
        (httpx.Response(401), "401"),
        (httpx.Response(302, headers={"Location": "https://example.com"}), "302"),
        (httpx.Response(200, content=b"{"), "JSON"),
        ({"articles": [], "meta": {"has_more": "false"}}, "has_more"),
        ({"articles": {}, "meta": {"has_more": False}}, "articles"),
    ],
)
def test_permanent_http_or_page_error_is_reported_without_retries(reply, reason):
    listing = MockListing([(START, reply)])

    _, result = listing.run()

    assert listing.waits == []
    assert (result.pages_read, result.status) == (0, "incomplete")
    assert reason in result.source_error


@pytest.mark.parametrize(
    "next_url",
    [
        None,
        "http://support.optisigns.com/api/v2/help_center/en-us/articles?page%5Bafter%5D=2",
        "https://example.com/api/v2/help_center/en-us/articles?page%5Bafter%5D=2",
        "https://support.optisigns.com/api/v2/help_center/en-us/articles/222?page%5Bafter%5D=2",
        "https://support.optisigns.com/api/v2/help_center/en-us/articles?page%5Bsize%5D=100",
    ],
)
def test_missing_or_untrusted_next_link_is_not_requested(pages, next_url):
    page = dict(pages["initial"], links={"next": next_url})
    listing = MockListing([(START, page)])

    articles, result = listing.run()

    assert [article.article_id for article in articles] == [101]
    assert result.status == "incomplete"
    assert "cursor" in result.source_error


def test_repeated_cursor_with_reordered_query_does_not_loop(pages):
    start, second, _ = page_urls(pages)
    repeated = "https://support.optisigns.com/api/v2/help_center/en-us/articles?page%5Bsize%5D=100&page%5Bafter%5D=second"
    page = dict(pages["second"], links={"next": repeated})
    listing = MockListing([(start, pages["initial"]), (second, page)])

    articles, result = listing.run()

    assert [article.article_id for article in articles] == [101, 102]
    assert result.status == "incomplete"
    assert "repeated" in result.source_error
