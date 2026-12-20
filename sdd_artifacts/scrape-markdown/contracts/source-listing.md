# Public source listing contract

**Version:** 1, planned · **Owner:** [Source ingestion](../../../kb/modules/source-ingestion.md)

Use anonymous GET on `https://support.optisigns.com/api/v2/help_center/en-us/articles.json` with `page[size]=100` on the first page. The response is a JSON object with an `articles` array and boolean `meta.has_more`. If it is true, `links.next` is a required URL string. Follow the returned same-origin article-list URL as supplied, including query and cursor. If it is false, stop. The process may stop earlier for the selected-record cap. [Zendesk cursor contract](https://developer.zendesk.com/api-reference/introduction/pagination/)

Each entry uses required `id` (positive integer), `locale` (string), `title` (non-empty string), `html_url` (absolute public article URL), `updated_at` (source timestamp), and `body` (non-blank HTML string). Optional `edited_at`, `created_at` and `section_id` retain present values per [source contract](../../../kb/contracts/source-article.md). Accept only `en-us` and use the first valid record per article ID and locale. Invalid eligible records produce per-article failures. Malformed page envelopes, exhausted retries, or a missing, foreign or repeated next link terminate further discovery as incomplete.

Synthetic terminal-page fixture:

```json
{
  "articles": [{
    "id": 101,
    "locale": "en-us",
    "title": "Pair a screen",
    "html_url": "https://support.optisigns.com/hc/en-us/articles/101",
    "updated_at": "2026-01-01T00:00:00Z",
    "body": "<h2 id=\"pair\">Pair</h2><p>Enter the pairing code.</p>"
  }],
  "meta": {"has_more": false}
}
```
