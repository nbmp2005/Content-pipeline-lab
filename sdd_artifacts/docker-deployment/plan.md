# Feature 04 technical plan

**Status** Proposed for approval · **Date** 2026-12-21 · [Specification](spec.md)

Package the existing Python 3.12 application and pinned requirements into one Linux container. Railway is the selected host. Use one cron service, one volume and the existing Gemini Developer API integration. [Technical decisions](research.md)

## 1. Container & Runtime

- Add a root `Dockerfile` using `python:3.12-slim`, `/app`, and the existing production requirements. Copy only `main.py` and runtime source. Use exec-form `ENTRYPOINT ["python", "-u", "main.py"]` and default `CMD ["--sync", "--deployment", "--state-dir", "/data/state", "--output-dir", "/data/articles"]`. This makes the Python process exit status the container status. Explicit Docker arguments replace the default arguments. The local `python main.py` default remains scrape-only. Add a `.dockerignore` allowlist for runtime source and dependency inputs, excluding credentials, local environments, caches, state, content and tests. [Dockerfile reference](https://docs.docker.com/reference/dockerfile/)
- Update `src/knowledge_indexing.py` and `.env.sample` for `API_KEY`. Prefer a nonempty runtime `GEMINI_API_KEY`, then runtime `API_KEY`, then the two local dotenv values in that order. Only provider modes validate credentials. Keep the key in runtime environment inputs and out of build arguments, image layers, diagnostics and public evidence. [Runtime contract](contracts/deployment-runtime.md)

## 2. Persistent Data & Railway Scheduling

- Add `--deployment` to `main.py` as a sync-only guard. Verify `/data` is a real Linux mount and both resolved paths are writable and under that mount before creating output or calling provider APIs. Check the mount table, not just directory existence. Acquire the existing manifest lock and run the stricter pairing check in `src/incremental_sync.py` against the complete store inventory before provider writes.
- Bootstrap with a newly provisioned, independently confirmed empty Gemini store and fresh Railway volume, after authorization. For a populated store, require valid confirmed or pending evidence for each remote document. Compare scoped identities and references against the existing manifest and allow only pending transitions the existing recovery rules can account for. Incomplete inventories, untracked documents, lost state, wrong scope and unexplained missing documents block writes. Never bootstrap the existing submission store from empty state. Retain `/data/state` and `/data/articles` together across runs.
- Document Railway dashboard setup in `docs/RAILWAY-DEPLOYMENT.md`. Use the root Dockerfile, one replica in one region, restart policy **Never**, no health check or public domain, and a volume at `/data`. Proposed schedule is `0 0 * * *` UTC, or 07:00 in Vietnam. For an authorized capped first run, use an explicit Railway start command with all default sync arguments and `--article-limit 3`. Railway's custom start command can replace the image entry point. Keep `--allow-replacement` off until destructive replacement is separately authorized. Verify plan eligibility and approved article scope before enabling a scheduled run. [Railway Cron](https://docs.railway.com/cron-jobs) · [Start command](https://docs.railway.com/deployments/start-command) · [Volumes](https://docs.railway.com/volumes)

## 3. Deployment Evidence & Validation

- Keep the existing sync stdout/stderr counts, run ID, UTC timestamps and exit status. During authorized acceptance, verify two invocations share the volume and store, then verify a scheduled invocation exits. An unchanged repeat must make zero remote writes. If a volume or provider error occurs, preserve private diagnostics and surface a nonzero status to Railway.
- After an actual Railway run, manually copy its allowlisted summary to `docs/evidence/railway-last-run.md`, review it for secrets and private identifiers, and link it from `README.md`. Verify signed-out access after separately authorized publishing to the public submission repository. Keep raw logs private. Use the existing repo for the artifact without adding hosting or an automatic publisher. [Railway logs](https://docs.railway.com/observability/logs)

Implement the groups in order with offline TDD and regressions. Account eligibility, actual mount permissions, scheduled execution and public artifact access remain live checks. Leave the AI Studio screenshot open. No database, web process, paid provisioning or deployment is part of this plan approval. [Test plan](test-plan.md) · [Checklist](checklists/plan.md)
