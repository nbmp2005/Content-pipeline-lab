# Module index

These are responsibility boundaries in a small Python pipeline. The feature plan will choose the concrete file layout.

| Module | Responsibility | Key output |
| --- | --- | --- |
| [Source ingestion](modules/source-ingestion.md) | Read public English article pages | Validated source article records |
| [Article normalization](modules/article-normalization.md) | Preserve source facts and structure in clean Markdown | Markdown and stable metadata |
| [Knowledge indexing](modules/knowledge-indexing.md) | API upload and indexing lifecycle | Confirmed index result and references |
| [Assistant query](modules/assistant-query.md) | Configure the provider UI assistant and grounded answers | Supported guidance and article citations |
| [Incremental sync](modules/incremental-sync.md) | Classify changes and coordinate durable state | Confirmed sync updates and per-article outcomes |
| [Scheduling and observability](modules/scheduling-observability.md) | Run the batch once and summarize the outcome | Exit status and run report |

[Module interfaces](modules/README.md) · [Contracts](contracts/README.md) · [Flows](flows/README.md)
