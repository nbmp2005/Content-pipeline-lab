# Docker & Deployment implementation · 2026-12-21

**Complete:** T001–T008 offline. **Pending:** T009 authorized Railway validation and T010 public evidence.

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

## Live acceptance

Railway execution and artifact publication were **NOT RUN**. T009 needs deployment authorization, confirmed account and usage limits, and a separate authorized store/volume pair. T010 needs an observed Railway run and publication authorization. The 31-document submission store was untouched. The Google AI Studio screenshot remains outstanding. [Deployment runbook](../../../docs/RAILWAY-DEPLOYMENT.md)
