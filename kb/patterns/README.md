# Patterns

- **Source and provider boundaries.** Isolate HTTP and provider SDK operations so article conversion and delta decisions can be verified with offline fixtures. [Module index](../MODULES.md)
- **Stable identity and deterministic content.** Track article ID and locale alongside a deterministic representation of content and citation metadata. Preserve source timestamps for provenance. [Normalized article](../contracts/normalized-article.md)
- **Durable confirmation after remote success.** Distinguish pending operation evidence from last confirmed index state. Reconcile interrupted work before retrying. [Recovery flow](../flows/recover-failed-sync.md)
- **One-shot execution.** Let the cloud scheduler invoke the same job as a local Docker run. Keep durable state and reviewable evidence across executions. [Scheduling](../modules/scheduling-observability.md)
