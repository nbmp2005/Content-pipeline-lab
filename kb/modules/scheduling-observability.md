# Scheduling and observability

**Responsibility (REQ-06–08).** Provide one Dockerized `main.py` execution locally and in a once-daily cloud schedule. Inject credentials via environment variables and make run evidence available to reviewers.

**Interface.** Railway builds the root `Dockerfile` from GitHub and runs `main.py` once per trigger. The daily UTC cron is `0 0 * * *`. Runtime credentials are injected through environment variables. A Railway Volume mounted at `/data` stores the JSON manifest under `/data/state` and Markdown under `/data/articles`. [Deployment decision](../ADR/001-railway-one-shot-sync.md) · [Run report](../contracts/run-report.md)

**Invariants and recovery.** Exit 0 on a successful one-shot execution. A failed or partial run reports its real outcome and surfaces failure to the scheduler. Sync state must survive container restarts. Keep logs free of credentials and private account data.

**Evidence and tests.** The owner reported two successful manual Railway runs. The first indexed three articles and the second skipped all three. Signed-out evidence access was verified. Automatic execution remains open. [Last-run evidence](../../docs/evidence/railway-last-run.md) · [Daily sync](../flows/daily-delta-sync.md) · [Recovery](../flows/recover-failed-sync.md)
