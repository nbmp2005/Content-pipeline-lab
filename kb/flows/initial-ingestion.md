# Initial ingestion

**Trigger and actors.** An operator runs the Python batch locally or in Docker. The job reads the public Help Center and submits Markdown to the selected provider via API.

**Preconditions.** Choose and configure the target provider and store, durable state and source scope. Supply secrets through the environment. A development run can use an article cap. Submission evidence covers at least 30 processed articles.

**Success path.**

1. Enumerate public `en-us` article pages and validate unique source records.
2. Convert each accepted article to Markdown with citation metadata and save the Markdown files.
3. Submit via API, verify indexing and persist confirmed entries.
4. Report discovery, additions, failures, successfully indexed files and counts with known provenance. Exit 0 on success.

**Alternates and failure.** A configured cap stops an intentionally limited run. An existing confirmed mapping goes through [delta sync](daily-delta-sync.md). Invalid records or failed submissions surface as failures without confirmed state for that version. Uncertain remote outcomes use [recovery](recover-failed-sync.md).

**Postconditions and acceptance.** Markdown and source metadata are available, confirmed indexed documents are usable for retrieval, and run evidence supports REQ-02, REQ-04 and REQ-06. [Requirements](../../docs/business/scope-and-requirements.md#assignment-requirements)

**Modules.** [Source ingestion](../modules/source-ingestion.md), [normalization](../modules/article-normalization.md), [indexing](../modules/knowledge-indexing.md), [incremental sync](../modules/incremental-sync.md), [scheduling and observability](../modules/scheduling-observability.md).
