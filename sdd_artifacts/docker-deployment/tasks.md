# Docker & Deployment tasks

**Status** T001–T008 complete. T009 manual runs verified, automatic cron execution pending. T010 public artifacts and signed-out access verified. SC-002 remains open pending T009. [Implementation notes](reports/implementation-notes.md) · [Specification](spec.md) · [Technical plan](plan.md) · [Test plan](test-plan.md)

## Group 1 · Container & Runtime

Package the existing CLI and support both credential names. Exit when offline tests verify credential precedence, the image’s default arguments, argument overrides, exit propagation and secret exclusion. Group 2 verifies the default command with the real pipeline.

- [X] T001 [FR-002/AC-002, NFR-001] Add offline tests in `tests/test_knowledge_indexing.py` for either runtime key, precedence over dotenv, empty values and missing credentials. Dependencies: none. Run `python -m pytest -q tests/test_knowledge_indexing.py`. Record RED for the missing `API_KEY` behavior and preserve the existing Gemini cases.
- [X] T002 [FR-002/AC-002, NFR-001] Add credential alias resolution in `src/knowledge_indexing.py` and document precedence in `.env.sample`. Depends on T001. Run `python -m pytest -q tests/test_knowledge_indexing.py tests/test_scrape_markdown.py`. Record GREEN and refactor with the same tests. Complete when provider modes accept either key and existing CLI behavior is preserved.
- [X] T003 [FR-001/AC-001, FR-002/AC-002, NFR-001] Add the opt-in image harness in `tests/test_docker_runtime.py`. Test Dockerfile and context prerequisites before building, then inspect image contents and history with dummy secret sentinels. Run the default and override commands with `--network none` and a temporary stub mounted at `/app/main.py` to verify arguments, exit `0` and a representative nonzero exit, and check logs for sentinels. Depends on T002. Run `$env:RUN_DOCKER_TESTS = '1'` then `python -m pytest -q tests/test_docker_runtime.py`. Record RED from the missing runtime packaging assertion, using a working Linux Docker daemon for the image tests.
- [X] T004 [FR-001/AC-001, FR-002/AC-002, NFR-001] Add `Dockerfile` and `.dockerignore` with Python 3.12 slim, pinned requirements, runtime-only files, the exec-form entry point and guarded sync defaults. Depends on T003. Run `docker build -t content-pipeline .` and rerun `python -m pytest -q tests/test_docker_runtime.py` with `RUN_DOCKER_TESTS=1`. Record GREEN and refactor with the same checks. Complete when the image runs once and propagates the stub’s status, explicit arguments override defaults and sentinel values are absent.

## Group 2 · Persistent Data & Railway Scheduling

Protect the store and its persistent state before any provider writes. Exit when two offline containers verify persistence and the Railway setup is documented.

- [X] T005 [FR-001/AC-001, FR-003/AC-003, NFR-002] Add offline tests in `tests/test_scrape_markdown.py` and `tests/test_incremental_sync.py` for the sync-only deployment flag, absent or unwritable mounts, escaped paths, empty and populated stores, incorrect scope, incomplete inventory, unexplained or missing documents, and verified pending recovery. Extend `tests/test_docker_runtime.py` to exercise the real entry point with fixture transports and two sequential containers sharing a disposable volume. Verify explicit scrape-only and indexing modes with fixtures, nonzero failure exit, and zero writes on the unchanged rerun. Depends on T004. Run `python -m pytest -q tests/test_scrape_markdown.py tests/test_incremental_sync.py` and `python -m pytest -q tests/test_docker_runtime.py` with `RUN_DOCKER_TESTS=1`. Record RED for the missing deployment guards and actual default runtime support.
- [X] T006 [FR-001/AC-001, FR-003/AC-003, NFR-002] Implement the sync-only guard in `main.py` and strict manifest/store pairing under the existing lock in `src/incremental_sync.py`. Depends on T005. Run `python -m pytest -q tests/test_scrape_markdown.py tests/test_incremental_sync.py` and `python -m pytest -q tests/test_docker_runtime.py` with `RUN_DOCKER_TESTS=1`. Record GREEN and refactor evidence. Complete when unsafe cases fail before provider writes, local modes retain their defaults, and the second container reads persisted articles and manifest state and makes zero provider writes for unchanged content.
- [X] T007 [FR-003/AC-003, FR-004/AC-004, FR-005/AC-005, NFR-001] Write `docs/RAILWAY-DEPLOYMENT.md` and link it from `README.md`. Document the root Dockerfile, one replica in one region, restart policy **Never**, no web server or public service, `/data` volume, runtime credentials, `0 0 * * *` UTC, the capped start command and matching-store recovery. Document how to capture a sanitized last-run summary. Depends on T006. Run `rg -n 'RAILWAY-DEPLOYMENT|0 0 \* \* \*|/data|--article-limit 3|Never' README.md docs/RAILWAY-DEPLOYMENT.md` and `git diff --check`. Complete when the instructions cover how to validate without pairing the submission store with empty state or enabling replacements.

## Group 3 · Deployment Evidence & Validation

Complete local acceptance first. After explicit authorization, verify a scheduled Railway run and publish sanitized evidence through the submission README.

- [X] T008 [FR-001/AC-001, FR-002/AC-002, FR-003/AC-003, FR-005/AC-005, NFR-001, NFR-002, SC-001] Run focused and full regressions, and check fixture log output against the run-report contract for discovery status, added, updated, skipped, failed, unresolved and confirmed indexing counts, run ID, UTC timestamps and exit status. Depends on T007. Run `python -m pytest -q`, `docker build -t content-pipeline .`, `docker run --rm --network none content-pipeline --help`, `python -m pytest -q tests/test_docker_runtime.py` with `RUN_DOCKER_TESTS=1`, and `git diff --check`. Record commands, outcomes and TDD evidence in `reports/implementation-notes.md`. Complete when the offline gates pass and fixture logs are checked for credential leakage. If a behavior gap appears, add a focused RED test before correcting it.
- [ ] T009 [FR-003/AC-003, FR-004/AC-004, FR-005/AC-005, NFR-001, NFR-002, SC-002] After live authorization, follow `docs/RAILWAY-DEPLOYMENT.md` with an isolated, independently confirmed empty store and its paired volume. Verify scope and account eligibility before provisioning or enabling cron. Repeat the approved capped run using the same pair, verify no writes for unchanged articles, then observe a scheduled invocation and its termination. Depends on T008. Verify the documented `python -u main.py --sync --deployment --state-dir /data/state --output-dir /data/articles --article-limit 3` command in Railway settings and reconcile both run summaries, volume state, UTC trigger and exit status against Railway deployment logs. Run `git diff --check` after updating `reports/implementation-notes.md` with sanitized results. Complete when scheduled execution and persistence are demonstrated. Record provider or quota blockers and stop if encountered.
- [X] T010 [FR-005/AC-005, NFR-001, SC-002] After an actual Railway run, create `docs/evidence/railway-last-run.md` from its allowlisted summary and link it from `README.md`. The public artifact can be verified after a live run. Full live acceptance (SC-002) also requires T009. Run `rg -n 'docs/evidence/railway-last-run.md' README.md` and `git diff --check`. Review against the private source log for accurate counts, timestamps and exit status and remove credentials and private identifiers. Obtain publication authorization and open the README’s published link signed out. Complete when a signed-out reviewer can read the verified artifact. Record the access check in `reports/implementation-notes.md`.

**Live progress** The project owner reported two successful manual runs with a three-article scope and the cron configuration. T009 stays open until a scheduled run is observed. T010 has sanitized [first-run](../../docs/evidence/railway-first-run.md) and [last-run](../../docs/evidence/railway-last-run.md) excerpts supplied by the owner. Both artifacts and the published README were verified signed out.

## Coverage and order

| Requirement | Acceptance | Tasks |
| --- | --- | --- |
| FR-001 · One-shot image and existing modes | AC-001 | T003–T006, T008 |
| FR-002 · Runtime credentials and context exclusions | AC-002 | T001–T004, T008 |
| FR-003 · Persistent volume and safe store pairing | AC-003 | T005–T009 |
| FR-004 · Single daily Railway job | AC-004 | T007, T009 |
| FR-005 · Logs, instructions and public evidence | AC-005 | T007–T010 |
| NFR-001 · Credential protection and approvals | AC-002, AC-005 | T001–T004, T007–T010 |
| NFR-002 · TDD, recovery and live authorization | AC-003, SC-001 | T005–T006, T008–T009 |

**Order** T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010. After task approval, run T001–T008 continuously. T001–T010 form the MVP path. There are no optional extra-credit tasks in this feature.

**New files** `Dockerfile`, `.dockerignore`, `tests/test_docker_runtime.py`, `docs/RAILWAY-DEPLOYMENT.md`, `reports/implementation-notes.md` under this feature, and `docs/evidence/railway-last-run.md` after an actual run. Unset `RUN_DOCKER_TESTS` with `Remove-Item Env:RUN_DOCKER_TESTS` after image checks so the standard suite stays Docker-independent.

**Approval gates** Obtain explicit authorization before live Railway deployment, store provisioning or live provider writes, and before public repository publication. Billing changes and destructive provider operations require separate authorization. Keep the existing 31-document submission store outside live validation.

**Done when** Behavior changes have RED, GREEN and refactor evidence, offline regressions pass, the scheduled one-shot run and volume persistence are verified, and the sanitized README artifact is accessible signed out. Record any blocked acceptance criterion as outstanding. The AI Studio screenshot remains a separate open submission item.
