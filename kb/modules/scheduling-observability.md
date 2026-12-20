# Scheduling and observability

**Responsibility (REQ-06–08).** Provide one Dockerized `main.py` execution locally and in a once-daily cloud schedule. Inject credentials via environment variables and make run evidence available to reviewers.

**Interface.** Accept validated runtime configuration, invoke the batch and produce exit status plus a [run report](../contracts/run-report.md). The planned entry point is `main.py` with `Dockerfile` at the repo root. Hosting and shared storage are [open](../ADR/README.md).

**Invariants and recovery.** Exit 0 on a successful one-shot execution. A failed or partial run reports its real outcome and surfaces failure to the scheduler. Sync state must survive container restarts. Keep logs free of credentials and private account data.

**Evidence and tests.** Verify summary counts and exit status with offline inputs and mocked dependencies. Verify scheduling, Docker, state persistence and log access through authorized smoke checks. [Daily sync](../flows/daily-delta-sync.md) · [Recovery](../flows/recover-failed-sync.md)
