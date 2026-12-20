# Feature 02 data model

| Entity | Identity and fields | Lifecycle |
| --- | --- | --- |
| Source article | Article ID and locale, title, canonical URL, source timestamps and HTML | Reuse Feature 01 source records and public pagination. The canonical URL is citation metadata. |
| Saved Markdown | Source article plus `Path` returned by `save_markdown`. Contents retain the exact source metadata block and Markdown body. | Only a successful write from this run produces input to indexing. One normalized file per source key. |
| Store and provider document | Store resource name and embedding model. Each upload attempt has a correlation ID alongside source metadata. Operation and document names are optional until returned. | One direct upload attempt per eligible file in the run. `pending` transitions to `indexed`, `failed`, or `unresolved`; only a confirmed active document is `indexed`. An unresolved attempt can be reconciled by a later read. |
| Managed chunk | Gemini-owned part of a provider document. Its count is optional provider evidence. | Gemini chunks and embeds server-side. No local chunk entity or inferred total. |
| Run report | Discovery completeness, selected, saved, acquisition/normalization/write failures, indexing results, chunk count or unavailable, exit status. | Counts belong to the current run. Reference IDs support reconciliation. [Contract](contracts/gemini-indexing.md) |
| Assistant answer | Question, answer text, and up to three canonical URLs tied to retrieved active documents. | Generated on demand. No conversation persistence required. |

Markdown stays local and documents stay in the selected store. A sync manifest entry and cross-run content-version comparison are Feature 03 responsibilities. Feature 02 does not mutate or delete previous versions. [Feature 01 output](../scrape-markdown/contracts/markdown-output.md) · [KB indexed document](../../kb/contracts/indexed-document.md)
