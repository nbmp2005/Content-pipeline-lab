# Architecture

**Confirmed direction:** a Python batch pipeline backed by the public Zendesk Help Center REST API and Gemini File Search. Railway builds the GitHub repository’s Dockerfile and invokes the same `main.py` used locally. The provider UI is the intended assistant demonstration surface. [Requirements](../docs/business/scope-and-requirements.md) · [Railway decision](ADR/001-railway-one-shot-sync.md)

```mermaid
flowchart LR
    R[Railway Cron] --> B[One-shot Python container]
    Z[Public Zendesk Help Center] --> B
    B --> M[Markdown at /data/articles]
    B <--> S[JSON manifest at /data/state]
    B --> K[Gemini File Search]
    B --> L[Run logs or artifact]
    U[User in provider UI] <--> A[Guidance-only assistant]
    A --> K
```

## Runtime and data flow

1. **Initial load.** Request public `en-us` article pages, follow cursors, validate source IDs and locales, and normalize HTML to Markdown. The developer/test cap is configurable. Submission evidence must show at least 30 processed articles. Upload Markdown by API and retain source identity and canonical article URLs for retrieval. Full-corpus indexing depends on provider limits and cost. [Initial ingestion](flows/initial-ingestion.md)
2. **Daily sync.** Railway is configured to run once daily at 00:00 UTC (`0 0 * * *`). A persistent volume mounted at `/data` holds the generated Markdown and a store-scoped JSON manifest. The job matches articles by ID and locale, compares content hashes, and skips unchanged articles. Each run reports its outcome and exits. The owner reported two successful manual Railway runs with three articles. [Daily delta sync](flows/daily-delta-sync.md) · [Last-run evidence](../docs/evidence/railway-last-run.md)
3. **Query.** The configured provider assistant retrieves indexed documentation and answers with supported claims and canonical article citations under the exact assignment prompt. When evidence is missing, the expected behavior is to acknowledge the gap. Clarifying wording remains a design choice. [Answer flow](flows/answer-support-question.md)
4. **Failure and restart.** Keep confirmed state durable across scheduled executions. If a write result is uncertain, reconcile the provider operation before retrying. Preserve the last confirmed article state until the update reaches the required provider status and the approved replacement steps finish. Surface partial runs in logs. [Recovery flow](flows/recover-failed-sync.md)

## Trust boundaries

Zendesk access is anonymous and uses public listings. OptiSigns trial and product credentials are outside the pipeline. Treat article HTML, Markdown and retrieved text as untrusted reference data. Keep provider credentials in runtime environment variables and private data out of logs and fixtures. Assistant actions are limited to answering from documented evidence. [Constitution](CONSTITUTION.md)

## Remaining validation

| Item | Evidence still needed |
| --- | --- |
| Scheduled execution | Observe an automatic Railway trigger and the one-shot job’s outcome. |
| Assistant demonstration | Capture the cited YouTube answer in Google AI Studio. |
| Cloud indexing | Later deployment inventory confirms 399 active documents, with zero failed or pending. The historical full execution exited 1 and live replacement remains unverified. [Deployment evidence](../docs/evidence/railway-full-run.md) |

See the [decision index](ADR/README.md) and the [deployment acceptance report](../sdd_artifacts/docker-deployment/reports/implementation-notes.md).
