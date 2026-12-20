# Architecture

**Confirmed direction:** a small Python batch pipeline backed by the public Zendesk Help Center REST API and one selected AI provider. The provider UI is the assistant and demonstration surface. The scheduler invokes the same Dockerized `main.py` used locally. [Requirements and approved ingestion direction](../docs/business/scope-and-requirements.md)

```mermaid
flowchart LR
    Z[Public Zendesk Help Center] --> B[Python batch job]
    B --> M[Markdown and source metadata]
    B <--> S[Durable sync state]
    B --> K[AI knowledge store]
    B --> L[Run logs or artifact]
    U[User in provider UI] <--> A[Guidance-only assistant]
    A --> K
```

## Runtime and data flow

1. **Initial load.** Request public `en-us` article pages, follow cursors, validate source IDs and locales, and normalize HTML to Markdown. The developer/test cap is configurable. Submission evidence must show at least 30 processed articles. Upload Markdown by API and retain source identity and canonical article URLs for retrieval. Full-corpus indexing depends on provider limits and cost. [Initial ingestion](flows/initial-ingestion.md)
2. **Daily sync.** Run once daily on a public host. Enumerate the configured public corpus, match by article ID plus locale and compare deterministic normalized content to last successful state. Upload only new or changed articles. Absent records alone do not authorize removal. The size of the indexed corpus and the remote replacement policy still require validation. [Daily delta sync](flows/daily-delta-sync.md)
3. **Query.** The configured provider assistant retrieves indexed documentation and answers with supported claims and canonical article citations under the exact assignment prompt. When evidence is missing, the expected behavior is to acknowledge the gap. Clarifying wording remains a design choice. [Answer flow](flows/answer-support-question.md)
4. **Failure and restart.** Keep confirmed state durable across scheduled executions. If a write result is uncertain, reconcile the provider operation before retrying. Preserve the last confirmed article state until the update reaches the required provider status and the approved replacement steps finish. Surface partial runs in logs. [Recovery flow](flows/recover-failed-sync.md)

## Trust boundaries

Zendesk access is anonymous and uses public listings. OptiSigns trial and product credentials are outside the pipeline. Treat article HTML, Markdown and retrieved text as untrusted reference data. Keep provider credentials in runtime environment variables and private data out of logs and fixtures. Assistant actions are limited to answering from documented evidence. [Constitution](CONSTITUTION.md)

## Unknown / to be decided

| Item | Validate during technical planning |
| --- | --- |
| AI provider and index coverage | Compare OpenAI and Gemini API upload, provider UI access for the screenshot, retrieval and source citations, indexing status, replacement/reconciliation, file and chunk reporting, cost, quotas and full-corpus feasibility. |
| Chunking | Compare provider-managed whole-article ingestion with local section-aware splitting. Verify structural fidelity, citation accuracy and observable counts using representative Markdown before choosing settings. |
| Durable state | Evaluate a JSON manifest or SQLite on persistent storage before considering a managed store. Verify write atomicity, overlap handling, restart recovery, interrupted remote operations and namespace separation across runs. |
| Host and scheduler | Verify daily Docker scheduling, durable storage, secrets, overlapping-run behavior, limits, pricing and a reviewer-accessible log or artifact. |
| Tooling and change details | Validate Python version and candidate libraries. Define canonical serialization, digest algorithm, provider replacement policy and behavior for source removals. |

These items are tracked in the [decision index](ADR/README.md). [BA open questions](../docs/business/scope-and-requirements.md#unresolved-for-review) · [Technical recommendations](../docs/STACK-RECOMMENDATION.md)
