# Incremental sync

**Responsibility (REQ-07).** Coordinate discovery, normalization, content comparison, delta uploads and state transitions. Process new and changed versions only. Absence from a listing is outside the routine add/update operation.

**Interface.** Compare [normalized articles](../contracts/normalized-article.md) against durable [sync state](../contracts/sync-state.md). Return article outcomes and confirmed state changes. Use the [provider adapter](../contracts/provider-adapter.md) to index or reconcile selected versions. Proposed location is under `src/`. [State and replacement choices](../ADR/README.md)

**Invariants and recovery.** Keep last-success state until indexing and required provider steps finish. Preserve pending identifiers and reconcile uncertain writes. Protect against overlapping executions in the same store scope. A capped or incomplete scan provides no evidence for deletion.

**Evidence and tests.** Track counts and failures for the [run report](../contracts/run-report.md). Test stable content, new and changed records, repeated runs, indexing failures, interruption before state commit, and safe restart with offline fixtures. [Daily sync](../flows/daily-delta-sync.md) · [Recovery](../flows/recover-failed-sync.md)
