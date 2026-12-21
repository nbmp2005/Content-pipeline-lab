# KB Changelog

`$kb-update` appends dated entries for project-wide KB changes. Entries include the request, evidence classification, changed KB files, decision impact, affected specifications and tasks, validation results, and unresolved items.

[KB index](INDEX.md)

## 2026-12-21 · Railway deployment and manual run evidence

- **Date** 2026-12-21.
- **Change request** Finalize Feature 04 documentation and record the live Railway deployment status.
- **Evidence classification** `USER-DECIDED` Railway deployment and persistent-volume direction. `OBSERVED` Project owner’s exact configuration and two manual run summaries. [First run](../docs/evidence/railway-first-run.md) · [Last run](../docs/evidence/railway-last-run.md)
- **Changed KB files** `INDEX.md`, `ARCHITECTURE.md`, `ADR/README.md`, `ADR/001-railway-one-shot-sync.md`, `modules/scheduling-observability.md`, `flows/daily-delta-sync.md`, `contracts/run-report.md`, `contracts/sync-state.md` and `CHANGELOG.md`.
- **Decision impact** Railway is the selected and deployed host. Native UTC cron and the `/data` volume are configured. The manual runs establish three-article upload and skip behavior.
- **Affected specifications and tasks** REQ-06–08, Feature 04 FR-003–005 and AC-003–005. T009 awaits an automatic run. T010 public evidence was verified. [Task checklist](../sdd_artifacts/docker-deployment/tasks.md) · [Implementation report](../sdd_artifacts/docker-deployment/reports/implementation-notes.md)
- **Validation results** Scoped Markdown link, evidence-count, task-status and whitespace checks passed. Both artifacts and the README returned HTTP 200 without authentication after commit `d16754c`. No live reruns were made.
- **Unresolved items** Automatic cron execution, Google AI Studio screenshot, live replacement and full-corpus cloud indexing.

## Final submission audit

- **Change request** Reconcile deployment evidence, configuration, and acceptance status.
- **Evidence** Owner-reported full execution exited 1. A separate later Gemini inventory confirmed 399 active, 0 failed, and 0 pending. [Deployment evidence](../docs/evidence/railway-full-run.md)
- **Decision impact** Railway and Gemini remain the selected services. The screenshot, observed automatic cron execution, exact managed chunk count, and live replacement remain open.
- **Affected references** `ARCHITECTURE.md`, `GLOSSARY.md`, `ADR/README.md`, `ADR/001-railway-one-shot-sync.md`, REQ-04 through REQ-08 and Feature 04 T009.
- **Validation** [Submission audit](../docs/submission-audit.md).
