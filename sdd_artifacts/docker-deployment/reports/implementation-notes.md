# Docker & Deployment implementation · 2026-12-21

**Complete:** T001–T008 offline. **Complete:** T010 public run artifacts and signed-out verification. **Partially verified:** T009 manual Railway validation. Automatic cron execution remains open.

The default image command runs `main.py --sync --deployment` with state and articles below `/data`. `main.py` confirms the Linux mount and verifies both resolved directories are writable before provider setup. The existing single-writer lock is held while `load_deployment_inventory()` checks the entire store against confirmed references and verified pending attempts. A fresh manifest can start only with an empty store. Explicit scrape-only and indexing commands keep their existing behavior. `load_gemini_config()` accepts `GEMINI_API_KEY` and `API_KEY` with runtime values taking precedence over dotenv.

## Offline results

| Check | Result |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q tests/test_knowledge_indexing.py tests/test_incremental_sync.py tests/test_scrape_markdown.py` | Exit `0`, 108 passed |
| `.venv/Scripts/python.exe -m pytest -q` | Exit `0`, 179 passed and 9 opt-in Docker tests skipped |
| `docker build -t content-pipeline .` | Exit `0`, built the Linux image from the root Dockerfile |
| `docker run --rm --network none content-pipeline --help` | Exit `0`, printed sync, deployment and existing mode options |
| `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider --basetemp $dockerTestTemp tests/test_docker_runtime.py` with `RUN_DOCKER_TESTS=1` and a new temporary directory | Exit `0`, 9 passed in 17.31 seconds |
| README and Railway runbook references, plus `git diff --check` | Exit `0` for both |

```powershell
rg -n 'RAILWAY-DEPLOYMENT|0 0 \* \* \*|/data|--article-limit 3|Never' README.md docs/RAILWAY-DEPLOYMENT.md
```

| Fixture container invocation | Discovery | Added | Updated | Skipped | Failed | Unresolved | Indexed | Fixture uploads / retirements | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| Default, fresh volume and empty store | Complete, 1 article | 1 | 0 | 0 | 0 | 0 | 1 | 1 / 0 | 0 |
| Default, same store and volume | Complete, 1 article | 0 | 0 | 1 | 0 | 0 | 0 | 0 / 0 | 0 |
| Default, missing volume | Incomplete, 0 articles | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 1 |

The fixture confirmed one persisted manifest entry, no pending entries, and the Markdown article with its canonical URL. The Docker checks verified UTC timestamps, run identity and log counts and found no dummy secret in the checked image metadata, history, filesystem or run output. The mocked delta tests also exercised a successful update and unresolved provider outcomes. [RED and GREEN evidence](tdd-evidence.md)

## Live Railway acceptance · 2026-12-21

**OBSERVED (project owner’s report and supplied Railway excerpts).** Railway connects directly to GitHub, builds the repository Dockerfile, runs the job once and exits, and mounts a persistent volume at `/data`. The daily schedule is configured as `0 0 * * *` UTC. Before deployment, the separate Gemini deployment store was created and its document list was verified empty. Its resource name is omitted from this report.

| Manual execution | Discovered | Saved | Added | Updated | Skipped | Indexed | Failed | Exit | Duration |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [First run](../../../docs/evidence/railway-first-run.md) | 3 | 3 | 3 | 0 | 0 | 3 | 0 | 0 | 32.07 s |
| [Second run](../../../docs/evidence/railway-last-run.md) | 3 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 0.87 s |

The second result demonstrates unchanged-article skips across the manually triggered runs and is consistent with the manifest persisting on the attached volume. The published excerpts preserve UTC timestamps, limited discovery, zero unresolved entries and the provider chunk count status of unavailable. Private run and resource identifiers are redacted. A retirement counter was not supplied. The three-article deployment check is separate from the [31-document submission indexing evidence](../../ai-indexing-assistant/reports/implementation-notes.md).

| Acceptance | Status |
| --- | --- |
| AC-003 / T009 · State reuse | Manual three-article rerun verified by project owner. Offline invalid-pair rejection remains covered by T005–T006. |
| AC-004 / T009 · Cron execution | Daily cron configured. The automatic trigger and its exit have yet to be observed. |
| AC-005 / T010 · Reviewer evidence | The published README and both sanitized artifacts returned HTTP 200 without authentication after commit `d16754c`. |

**Outstanding:** Observe one automatic Railway run and capture the Google AI Studio cited-answer screenshot. Live replacement remains unverified. The reported full execution discovered and saved 399 articles, newly indexed 393, skipped 3, failed 3, and exited 1. A later read-only Gemini inventory returned 399 active, 0 failed, and 0 pending. [Full execution and inventory](../../../docs/evidence/railway-full-run.md) This documentation update made no live requests and changed no application code. [Deployment runbook](../../../docs/RAILWAY-DEPLOYMENT.md)
