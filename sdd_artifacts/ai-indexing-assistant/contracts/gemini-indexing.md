# Gemini indexing and batch result contract

**Version** 1 proposed · **Owner** `src/knowledge_indexing.py` for indexing, `main.py` for batch reporting.

| Boundary | Required fields | Optional fields |
| --- | --- | --- |
| Upload input | Store resource name, current-run Markdown path, `article_id` integer, `locale`, `title`, `article_url`, `updated_at` and unique `upload_attempt_id` strings | `edited_at`, `created_at` source strings |
| Per-document result | Article ID and locale, attempt ID, store, outcome `indexed`, `failed` or `unresolved` | Operation name, document name, confirmed chunk count as a nonnegative integer, sanitized error stage/status/reason |
| Batch summary | Feature 01 discovery, selected, saved, and failure counts, plus indexed, indexing failed, unresolved, not attempted, and exit status in indexing mode | Provider chunk total when available; otherwise display `unavailable` |

Use source strings as custom metadata and preserve their values in the Markdown. A file that was not saved by this run never enters this boundary. In indexing mode, `saved = indexed + indexing_failed + unresolved + not_attempted`. Only a verified `STATE_ACTIVE` document counts as indexed. An explicit failure is distinct from a write with an unknown outcome. Use a unique metadata match when the operation lacks a document reference and preserve available references on ambiguity. The batch result is nonzero on incomplete discovery or failed, unresolved, or unattempted required work.

Synthetic per-document result:

```json
{
  "article_id": 101,
  "locale": "en-us",
  "upload_attempt_id": "example-attempt-101",
  "store": "fileSearchStores/example",
  "outcome": "unresolved",
  "operation_name": "fileSearchStores/example/upload/operations/example-101",
  "chunk_count": null,
  "reason": "Indexing deadline reached while the document was pending"
}
```

An unresolved result requires inspection of the known operation, document or matching attempt metadata before another upload. The report represents run observations and imposes no sync-state storage format. [Indexed document](../../../kb/contracts/indexed-document.md) · [Feature 01 Markdown output](../../scrape-markdown/contracts/markdown-output.md)
