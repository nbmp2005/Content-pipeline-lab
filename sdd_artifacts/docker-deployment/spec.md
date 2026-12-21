# Feature 04 — Docker & Deployment

**Feature** `docker-deployment` · **Status** Draft for approval · **Date** 2026-12-21 · **Owner** Project owner

**Inputs** [Assignment §3 and deliverables, p. 4](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=4), [approved discovery](../../docs/business/scope-and-requirements.md#assignment-requirements), [one-shot job and run-report contract](../../kb/modules/scheduling-observability.md), [Incremental Sync live evidence](../incremental-sync/reports/implementation-notes.md), and the owner's Railway direction.

## Outcome and scope

An operator can run one container locally or have Railway start it once per day. The container invokes the existing incremental sync, writes its manifest and generated articles to the mounted `/data` volume, reports the run, and exits. A submission reviewer can open a public, sanitized artifact from a real Railway run through the README.

The feature packages the existing app and configures one Railway cron service with one instance. It excludes a web server, a separate scheduler, additional infrastructure, source-removal deletion and changes to assistant behavior. The [exact assistant prompt](../../docs/business/scope-and-requirements.md#prescribed-system-prompt) remains in force. The Google AI Studio screenshot remains a separate outstanding submission requirement.

## Scenarios

| ID | Priority and group | Independent verification |
| --- | --- | --- |
| US-01 | P1 · Container & Runtime | Build the image, inspect its contents and run the default job against fixtures for success and failure. Verify both credential names and the existing explicit modes. AC-001–002. |
| US-02 | P1 · Persistent Data & Railway Scheduling | Verify store/manifest pairing with fixtures, then observe volume persistence and a daily cron run in an authorized Railway environment. AC-003–004. |
| US-03 | P1 · Deployment Evidence & Validation | Compare a sanitized public last-run artifact against a real Railway execution and open its README link without signing in. AC-005. |

## Requirements and traceability

| ID | Requirement | Source and verification |
| --- | --- | --- |
| FR-001 | Provide `Dockerfile` and `.dockerignore`. The image MUST run the existing sync once by default and propagate its exit status. The scrape-only and initial indexing modes MUST remain available through explicit commands, with existing local CLI defaults preserved. | Assignment REQ-06, owner direction · AC-001 |
| FR-002 | The runtime MUST accept the assignment's `API_KEY` or the existing `GEMINI_API_KEY`. Credentials MUST be injected at runtime. Exclude `.env` and other secret files, local environments, test caches and unnecessary files from the Docker build context. | Assignment REQ-06, REQ-08, owner direction · AC-002 |
| FR-003 | The deployed job MUST use a Railway Volume mounted at `/data` for both the store-scoped manifest and the generated Markdown. A fresh manifest MAY initialize an independently confirmed empty store. A populated store MUST be paired with a valid manifest for that store and verified baseline or recovery evidence. The existing 31-document submission store MUST NOT be used with an empty manifest. Missing persistence, wrong store scope or an unverified pairing MUST fail before provider writes. | Owner direction, [sync manifest contract](../incremental-sync/contracts/sync-manifest.md) · AC-003 |
| FR-004 | Configure a single Railway instance to invoke the one-shot job once daily via Railway Cron, with a documented UTC schedule. The service MUST exit after the job and MUST NOT run a web server or listen on a public port. | Assignment REQ-07, owner direction. [Railway Cron Jobs](https://docs.railway.com/cron-jobs) · AC-004 |
| FR-005 | Preserve the existing added, updated, skipped, failed and unresolved counts in logs, alongside discovery status, confirmed indexing outcomes and exit status. Provide deployment instructions and a README link to a public, sanitized last-run artifact from an actual Railway execution. The artifact MUST show the observed outcome, including a failure if the captured run failed. | Assignment REQ-07–08, owner direction, [run-report contract](../../kb/contracts/run-report.md). [Railway logs](https://docs.railway.com/observability/logs) · AC-005 |
| NFR-001 | Keep API keys out of source, image layers, runtime logs and the public artifact. Paid provisioning, billing changes and destructive provider actions require separate explicit authorization. | Assignment REQ-08, owner direction, [repository instructions](../../AGENTS.md) · AC-002, AC-005 |
| NFR-002 | Follow offline RED → GREEN → refactor for behavior changes. Live deployment and provider-write validation require explicit authorization. Preserve the sync's single-writer and recovery guarantees. | Owner direction, [constitution](../../kb/CONSTITUTION.md) · AC-003, SC-001 |

## Acceptance criteria

| ID | Given | When | Then |
| --- | --- | --- |
| AC-001 | A built image and mocked success and failure outcomes | The default container command runs, and explicit scrape-only and indexing modes are exercised separately | The default invokes one sync and terminates. Success exits `0`. Failures preserve the application's nonzero exit status. Alternate modes still run as documented. |
| AC-002 | Test runs with each credential name individually, both names set, and neither name set | The container and local CLI validate configuration | Each name works on its own. A documented precedence is applied when both are set. Missing credentials fail cleanly for provider modes. Sentinel secrets are absent from the image and logs. |
| AC-003 | A writable `/data` mount with a verified store/manifest pair, plus cases with absent or unusable persistence, wrong scope, or a populated store and an empty manifest | Two container instances run in succession or a pairing check fails | The second instance reads the first run's confirmed state and reports zero uploads for unchanged content. Invalid configurations fail before provider writes. The original submission store remains protected from empty-state initialization. |
| AC-004 | An authorized Railway cron service and its attached `/data` volume | A daily trigger starts the job | The configured UTC schedule is visible, one instance runs without a web server, and the process exits. Evidence records the scheduled execution and persistent volume state. [Railway volumes](https://docs.railway.com/volumes) |
| AC-005 | A real Railway execution log | The operator prepares the submission artifact | The README links to a publicly readable, sanitized artifact showing run time, exit status, and the required counts. The reviewer can open it signed out. |

## Data, success and open decisions

- **Data.** Runtime credentials and store configuration, persistent manifest and generated Markdown, daily schedule, run logs and a sanitized public artifact. [Run-report contract](../../kb/contracts/run-report.md)
- **SC-001 · Offline.** Focused tests and regressions verify container exit behavior, credential compatibility, store pairing, and unchanged reruns. [Repository instructions](../../AGENTS.md)
- **SC-002 · Live.** After authorization, observe a scheduled Railway run with the paired volume and verify the README's public evidence link. Features 01–03 provide the existing ingestion, indexing and sync evidence. [Assignment §3](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=4)
- **RISK-001 · First deploy.** Planning must select and verify either a fresh empty deployment store or a verified store/manifest pair. Lost or mismatched volume state must stop writes. The 31-document submission store has no verified hash baseline for an empty-manifest start. [Incremental Sync evidence](../incremental-sync/reports/implementation-notes.md)
- **RISK-002 · Railway execution and evidence.** Railway uses UTC and skips the next trigger if the previous job is still active. The daily time, account eligibility and public artifact location remain open. Confirm resource eligibility and costs before authorizing deployment. [Railway Cron Jobs](https://docs.railway.com/cron-jobs) · [Railway pricing](https://docs.railway.com/pricing)
