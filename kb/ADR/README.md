# Architecture decisions

The [approved BA direction](../../docs/business/scope-and-requirements.md#approved-ingestion-direction) fixes the public `en-us` source, corpus and development limits, and daily content comparison. The [architecture](../ARCHITECTURE.md) records the Python batch design and guidance-only boundary.

Use the [ADR template](template.md) when technical validation supports a proposal or acceptance. Exact options and evidence belong in the decision record.

| Decision to validate | Evidence to consult |
| --- | --- |
| AI provider, indexing lifecycle and corpus coverage | [OQ-02](../../docs/business/scope-and-requirements.md#unresolved-for-review) and provider candidates in the [stack recommendation](../../docs/STACK-RECOMMENDATION.md#3-ai-provider-decision) |
| Chunking and count evidence | [Chunking options](../../docs/STACK-RECOMMENDATION.md#4-chunking-strategy) |
| Persistent state, comparison and recovery | [Sync state contract](../contracts/sync-state.md) and [sync requirements](../../docs/STACK-RECOMMENDATION.md#5-incremental-synchronization-requirements) |

| Accepted decision | Remaining verification |
| --- | --- |
| [ADR 001 · Railway one-shot sync](001-railway-one-shot-sync.md) | Automatic cron execution. OQ-04’s host selection is resolved and the last-run evidence was verified signed out. |
