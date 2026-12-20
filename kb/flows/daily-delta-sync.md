# Daily delta synchronization

**Trigger and actors.** The public cloud scheduler invokes the Dockerized Python batch once daily.

**Preconditions.** A valid store and durable state are accessible. The source is the public cursor-paginated `en-us` listing. Credentials for provider access come from the runtime environment.

**Success path.**

1. Reconcile unfinished operations. Re-scan the configured source scope and normalize accepted articles.
2. Compare normalized content against confirmed state by article ID and locale. Classify additions, changes and skips.
3. Apply only the eligible new and changed records. Verify indexing and the approved replacement steps before updating confirmed state.
4. Publish discovered, added, updated, skipped, failed and indexed counts. Expose logs or the last-run artifact and exit.

**Alternates and failure.** A full unchanged scan completes with zero uploads. An incomplete or capped scan does not establish a removal. A provider or state failure keeps the affected confirmed mapping and follows [recovery](recover-failed-sync.md).

**Postconditions and acceptance.** Confirmed state survives the invocation. Only eligible deltas were uploaded, with observable evidence for REQ-06, REQ-07 and REQ-08. [Requirements](../../docs/business/scope-and-requirements.md#assignment-requirements)

**Modules.** [Scheduling](../modules/scheduling-observability.md), [ingestion](../modules/source-ingestion.md), [normalization](../modules/article-normalization.md), [sync](../modules/incremental-sync.md), [indexing](../modules/knowledge-indexing.md).
