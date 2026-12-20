# Sync manifest and recovery contract

**Owner** `src/incremental_sync.py` · **Version** 1 proposed · **Store scope** one canonical state directory per store.

| Record | Required fields | Optional fields |
| --- | --- | --- |
| Manifest | `version` integer, `hash_scheme` string, full `store` resource name, `confirmed` and `pending` objects keyed by `locale/article_id` | None |
| Confirmed entry | `content_hash` as lowercase SHA-256 hex, full `document_name` in the named store | None |
| Pending entry | `target_hash` as lowercase SHA-256 hex, unique `attempt_id` string, `phase` as `upload_prepared` or `retirement_prepared` | `operation_name`, `prior_document_name`, `replacement_document_name`. Retirement requires both document references. |

The hash scheme `sha256-markdown-v1` hashes the compact UTF-8 JSON array `[title, canonical_url, markdown_body]`. A pending record may coexist with a confirmed record for the same key. Only one attempt is pending per key. The manifest excludes credentials and raw article bodies. A verified seed uses this same schema, with no fabricated hashes or inferred document identifiers.

```json
{
  "version": 1,
  "hash_scheme": "sha256-markdown-v1",
  "store": "fileSearchStores/example",
  "confirmed": {},
  "pending": {
    "en-us/101": {
      "target_hash": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "attempt_id": "example-attempt-101",
      "phase": "upload_prepared"
    }
  }
}
```

- **Before upload.** Persist `upload_prepared` before submission. Submit the same byte snapshot used for the hash projection and use the saved attempt ID as provider metadata. Store the provider operation and document references when returned. A successful new document reaches `STATE_ACTIVE` before it moves to `confirmed`.
- **Before retirement.** Require a present source key, explicit authorization, an active scoped replacement and the exact scoped old reference associated with the same article. Persist `retirement_prepared` first. Verify old-document absence after the request, then publish the new confirmed entry and remove pending together. A provider error does not overwrite the prior confirmed entry.
- **On restart.** Inspect saved references or a unique matching attempt in a complete store inventory. For retirement with a lost response, verify the replacement is still active and that the exact old reference is absent from the accessible store. An unrelated `404`, permission failure, or incomplete inventory leaves the operation unresolved. A crash before upload returns may leave no provider match, which does not prove that a write had no effect.
- **On local failure.** Hold the same OS lock across reads, writes and remote operations. A failure to open, validate, lock or publish the manifest halts writes. Publish through a flushed and synced temporary file in the same directory and atomically replace the prior manifest. A process restart gets either the prior record or the new one. State must remain accessible on the same filesystem between runs.

Existing [source normalization](../../scrape-markdown/contracts/markdown-output.md) and [Gemini index results](../../ai-indexing-assistant/contracts/gemini-indexing.md) are reused. The uploader's caller-supplied attempt ID is additive. Run reporting follows the [KB run contract](../../../kb/contracts/run-report.md) with additional unresolved and not-attempted counts.
