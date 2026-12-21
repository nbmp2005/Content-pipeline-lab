# Docker & Deployment TDD evidence

## T001–T002 · Runtime credential aliases · 2026-12-21

- **FR-002 / AC-002, NFR-001.** Added runtime and dotenv precedence, empty value, missing key, and masked representation checks in `tests/test_knowledge_indexing.py`.
- **RED:** `.venv/Scripts/python.exe -m pytest -q tests/test_knowledge_indexing.py` exited `1` with 4 failed and 35 passed. The old configuration ignored `API_KEY` and only advertised the Gemini-specific key on failure.
- **GREEN:** The same command exited `0` with 39 passed after changes to `src/knowledge_indexing.py` and `.env.sample`.
- **Refactor and regression:** `.venv/Scripts/python.exe -m pytest -q tests/test_knowledge_indexing.py tests/test_scrape_markdown.py` exited `0` with 61 passed. `git diff --check` passed. No separate lint or type command is specified by the plan.

## T003–T004 · Docker image and build context · 2026-12-21

- **FR-001 / AC-001, FR-002 / AC-002, NFR-001.** Added `tests/test_docker_runtime.py` with a PID 1 argument/exit fixture and dummy build-context secrets.
- **RED:** With `RUN_DOCKER_TESTS=1`, `.venv/Scripts/python.exe -m pytest -q tests/test_docker_runtime.py` exited `1` with 1 failed and 4 skipped. The root Dockerfile was absent. The first runnable image checks then exited `1` with 1 failed and 4 passed because the ignore rules admitted a dummy secret under `src/`.
- **GREEN:** Added `Dockerfile` and `.dockerignore` with explicit runtime inputs, including exclusion of nested files unless allowlisted. `docker build -t content-pipeline .` passed. The opt-in suite passed all 5 tests using a fresh `--basetemp` and `-p no:cacheprovider` to avoid host pytest cache permissions during local Docker access.
- **Refactor and regression:** Verified PID 1, argument overrides, exits `0` and `7`, image metadata/history, filesystem and fixture logs. `git diff --check` passed. The local daemon initially required Docker Desktop startup and host-level Docker access.

## T005–T006 · Deployment storage and pairing · 2026-12-21

- **FR-001 / AC-001, FR-003 / AC-003, NFR-002.** Added CLI and pairing regressions in `tests/test_scrape_markdown.py` and `tests/test_incremental_sync.py`. Extended `tests/test_docker_runtime.py` with the actual entry point and a test-only `tests/fixtures/docker_sitecustomize.py` fixture.
- **RED:** `.venv/Scripts/python.exe -m pytest -q --tb=short tests/test_scrape_markdown.py tests/test_incremental_sync.py` exited `1` with 24 failed and 45 passed. The CLI lacked the deployment flag and the pairing validator was absent. The opt-in Docker suite with `--tb=short` independently exited `1` with 2 failed and 7 passed because the real default command rejected `--deployment` with exit `2`.
- **GREEN:** After changes to `main.py` and `src/incremental_sync.py`, the focused CLI/sync command exited `0` with 69 passed. The Docker suite exited `0` with all 9 passing.
- **Refactor and regression:** Reused the existing directory write probe and inventory loader. The first fixture run persisted the confirmed reference and generated Markdown on `/data`. The second reused them with no provider writes. The missing-volume run exited `1`. Regression tests covered pending recovery and sanitized inventory failures. `git diff --check` passed.
