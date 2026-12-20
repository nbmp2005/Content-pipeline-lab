# Contract index

These are version 1 conceptual contracts for design and review. They define project-owned meaning rather than SDK payloads or a storage schema. The plan will choose concrete types, serialization and provider mappings. Changes that break an invariant need a version decision and impact review.

| Contract | Boundary |
| --- | --- |
| [Source article](source-article.md) | Public article listing to normalization |
| [Normalized article](normalized-article.md) | Markdown, metadata and comparison input |
| [Indexed document](indexed-document.md) | Indexed references to query and sync |
| [Sync state](sync-state.md) | Durable confirmed state and recovery evidence |
| [Provider adapter](provider-adapter.md) | Upload, indexing, retrieval and lifecycle operations |
| [Run report](run-report.md) | Outcomes and counts for local and scheduled runs |
