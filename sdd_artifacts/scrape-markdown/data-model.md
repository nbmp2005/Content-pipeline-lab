# Data model

| Entity | Identity and fields | Lifecycle |
| --- | --- | --- |
| Source article | `(article_id, locale)`, title, canonical URL, HTML body, source update/edit/creation times and supplied section ID | Untrusted API record → validated English record → selected once per run. Invalid records are reported. [Listing contract](contracts/source-listing.md) |
| Normalized document | Same source key and metadata, deterministic Markdown body, derived local path | Selected → normalized → saved, or failed. Only a fully written file takes the destination name. A later successful run may replace the same file. [Output contract](contracts/markdown-output.md) |
| Run summary | Counts for successfully validated pages, selected records, successful saves, article failures and source errors. Listing status is `complete`, `limited` or `incomplete`. | Record the result once after processing. Source errors report a page failure independently from article failures. `selected` includes later normalization/write failures. Invalid records can count as article failures before selection, so the totals need not balance to `selected`. A successful retry is not a final source error. |

Markdown and source metadata persist as files. Temporary files are cleaned up after normal completion or a handled write failure. An interrupted run may leave a temporary file. Such files never count as Markdown outputs. The operator can rerun safely because the source key maps to the same filename. There is no manifest, chunk, provider record or database in this feature.
