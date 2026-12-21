# ADR 001 · Railway one-shot sync

**Status** Accepted · **Recorded** 2026-12-21

## Context and decision

REQ-06–08 call for a Dockerized one-shot job, daily execution, persistent sync state and reviewer-accessible run evidence. The project owner selected Railway. The deployed service builds the root Dockerfile from GitHub, runs the existing Python sync and exits. Native Railway Cron is configured for `0 0 * * *` UTC. [Assignment requirements](../../docs/business/scope-and-requirements.md#assignment-requirements) · [Feature plan](../../sdd_artifacts/docker-deployment/plan.md)

Use a persistent Railway Volume at `/data`. Keep the store-scoped JSON manifest at `/data/state` and normalized articles at `/data/articles`. Pair the volume with the configured Gemini store. Use the repository’s sanitized last-run artifact for reviewer evidence. No separate scheduler or log host is needed. [Deployment runbook](../../docs/RAILWAY-DEPLOYMENT.md) · [Runtime contract](../../sdd_artifacts/docker-deployment/contracts/deployment-runtime.md)

## Evidence and limits

**USER-DECIDED** Railway, one-shot execution and persistent storage. **OBSERVED (project owner’s report)** Two successful manual three-article runs, with three documents indexed on the first and three unchanged articles skipped on the second. The published evidence was verified signed out. Automatic cron execution and live replacement remain open. The full run exited 1 and a separate later inventory confirmed 399 active documents. [Full-run evidence](../../docs/evidence/railway-full-run.md) [First run](../../docs/evidence/railway-first-run.md) · [Last run](../../docs/evidence/railway-last-run.md)
