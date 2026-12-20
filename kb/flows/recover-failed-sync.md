# Recover a failed sync

**Trigger and actors.** A retry or scheduled restart finds a failed or interrupted run. The batch reconciles durable state and provider evidence.

**Preconditions.** The previous confirmed state remains readable and available pending operation references were retained.

**Success path.**

1. Check pending operations against observed provider status and the approved replacement policy.
2. If the target already succeeded, finish any required confirmed transition without duplicating the upload. If it failed and retry is known to be safe, resume from the last confirmed step.
3. Commit confirmed article state after successful required operations. Resume remaining eligible articles.

**Alternates and failure.** If the remote result remains ambiguous, report the operation as unresolved and retain the previous confirmed state. If the remote write succeeded but state commit failed, reconcile before any second write. An incomplete scan cannot authorize removals.

**Postconditions and evidence.** Logs identify recovered, skipped and unresolved operations and actual article counts. Confirmed state remains safe across runs. Verify duplicate prevention and truthful success for REQ-07 and repository recovery rules. [Assignment requirements](../../docs/business/scope-and-requirements.md#assignment-requirements) · [Repository instructions](../../AGENTS.md)

**Modules.** [Sync](../modules/incremental-sync.md), [indexing](../modules/knowledge-indexing.md), [scheduling and observability](../modules/scheduling-observability.md).
