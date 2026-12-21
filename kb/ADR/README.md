# Architecture decisions

The [approved BA direction](../../docs/business/scope-and-requirements.md#approved-ingestion-direction) fixes the public `en-us` source, corpus and development limits, and daily content comparison. The [architecture](../ARCHITECTURE.md) records the Python batch design and guidance-only boundary.

Use the [ADR template](template.md) when technical validation supports a proposal or acceptance. Exact options and evidence belong in the decision record.

| Decision to validate | Evidence to consult |
| --- | --- |
| AI Studio and provider chunk counts | Existing API store selection in Playground and the required screenshot remain unverified. Gemini omitted exact managed chunk counts. [Feature 02 evidence](../../sdd_artifacts/ai-indexing-assistant/reports/implementation-notes.md) |
| Sync recovery | JSON and SHA-256 are implemented. Live replacement awaits verification. [Sync state contract](../contracts/sync-state.md) |

| Accepted decision | Remaining verification |
| --- | --- |
| Gemini File Search with managed 512-token chunks, 100-token overlap, and `gemini-embedding-001` | [Indexing contract](../../sdd_artifacts/ai-indexing-assistant/contracts/gemini-indexing.md) |
| [ADR 001 · Railway one-shot sync](001-railway-one-shot-sync.md) | Automatic cron execution. OQ-04’s host selection is resolved and the last-run evidence was verified signed out. |
