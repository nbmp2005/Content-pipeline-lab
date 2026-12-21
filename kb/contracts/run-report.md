# Run report

Version 1. Owned by [scheduling and observability](../modules/scheduling-observability.md). Output may be structured logs or a reviewer-accessible run artifact.

| Field | Type and meaning |
| --- | --- |
| Run identity and time | Required run ID and start/end timestamps |
| Scope and outcome | Required locale, configured article cap when present, and success, partial or failed outcome |
| Article counts | Required non-negative integers for discovered unique articles, added, updated, skipped, and failed. Added/updated count only successful confirmed changes. Mark scan completeness so a truncated listing is visible. |
| Indexing count | Required count of articles successfully indexed during the run. Record successful embedded file counts in their own unit when available. |
| Chunk counts | Separate optional local-chunk and provider-reported embedded-chunk counts. Use unavailable when the provider exposes no count. |
| Failure details | Stage, record identity when known, and concise reason when a failure occurs |
| Reviewer evidence | A link to daily job logs or the last-run artifact for submission |

A source-page failure may fail a run independently of article failures. Do not count a pending upload as indexed. For example, a successful run discovering 30 unchanged articles reports 30 skips and zero additions, updates and newly indexed articles.

A sanitized public summary is a snapshot of available run evidence. Label unavailable fields, preserve the observed outcome and exit status, and exclude raw logs, credentials and private resource identifiers. [Manual Railway run summary](../../docs/evidence/railway-last-run.md)
