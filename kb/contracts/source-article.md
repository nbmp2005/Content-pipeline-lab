# Source article

Version 1. Owned by [source ingestion](../modules/source-ingestion.md). Fields describe the retained source record.

| Field | Type and requirement |
| --- | --- |
| Article ID | Required positive integer from Zendesk `id` |
| Locale | Required string. Eligible records carry `en-us`. |
| Title | Required non-empty string |
| Canonical URL | Required absolute public article URL from `html_url` |
| Body | Required non-empty HTML string from `body` |
| Source update time | Required source timestamp from `updated_at` for an accepted record |
| Source edit and creation times | Optional timestamps when supplied. Preserve `edited_at` and `created_at` separately. |
| Section ID | Optional source integer |

Identity is article ID plus locale. Keep actual source timestamps and report missing or invalid required data as a record failure. Never synthesize a title, timestamp or URL. Example identity for the observed YouTube guide is `(360051014713, en-us)`. [Article evidence](../../docs/references/source-registry.md#sample-articles)
