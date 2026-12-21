# Daily delta synchronization

**Trigger and actors.** Railway Cron is configured for 00:00 UTC daily (`0 0 * * *`). The service can also be triggered manually. Each trigger invokes one Dockerized Python batch execution.

**Preconditions.** The configured Gemini store matches the JSON manifest on the writable `/data` volume. The source is the public cursor-paginated `en-us` listing. Credentials for provider access come from the runtime environment.

**Success path.**

1. Reconcile unfinished operations. Re-scan the configured source scope and normalize accepted articles.
2. Compare normalized content against confirmed state by article ID and locale. Classify additions, changes and skips.
3. Apply only the eligible new and changed records. Verify indexing and the approved replacement steps before updating confirmed state.
4. Publish discovered, added, updated, skipped, failed and indexed counts. Expose logs or the last-run artifact and exit.

**Alternates and failure.** A full unchanged scan completes with zero uploads. An incomplete or capped scan does not establish a removal. A provider or state failure keeps the affected confirmed mapping and follows [recovery](recover-failed-sync.md).

**Postconditions and acceptance.** Confirmed state survives the invocation and the job exits. The three-article manual rerun reported skips only. Public access to the evidence link was verified for REQ-07 and REQ-08. Automatic execution awaits verification. [Requirements](../../docs/business/scope-and-requirements.md#assignment-requirements) · [Deployment acceptance](../../sdd_artifacts/docker-deployment/reports/implementation-notes.md)

**Modules.** [Scheduling](../modules/scheduling-observability.md), [ingestion](../modules/source-ingestion.md), [normalization](../modules/article-normalization.md), [sync](../modules/incremental-sync.md), [indexing](../modules/knowledge-indexing.md).
