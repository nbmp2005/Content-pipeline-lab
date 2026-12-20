# Scrape & Markdown TDD evidence

## T001 — Local test setup (2026-12-20)

Python 3.12.16 in the ignored `.venv`. Direct pins: HTTPX 0.29.0, Beautiful Soup 4.15.0, markdownify 1.2.4, and pytest 9.2.0. The release pins match the approved library choices.

- `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt --disable-pip-version-check --no-cache-dir --retries 1 --timeout 15` installed the runtime and test dependencies. After pinning pytest to the resolved version, `.\.venv\Scripts\python.exe -m pip install --no-index --disable-pip-version-check -r requirements-dev.txt` confirmed the environment satisfied all pins.
- `.\.venv\Scripts\python.exe -m pip check` found no broken requirements. `.\.venv\Scripts\python.exe -m pytest --version` reported pytest 9.2.0.
- The default system Python was 3.10. A temporary uv bootstrap in ignored `.cache/` obtained Python 3.12. uv is not a project dependency.

## T002–T003 — Public source ingestion (2026-12-20)

- **Requirement/AC:** FR-001, FR-002, FR-003 and FR-006. AC-001, AC-002, AC-003, AC-005 and AC-006 for the source stage. NFR-001 and AC-007 for offline evidence.
- **Tests and fixture:** `tests/test_source_ingestion.py` and `tests/fixtures/zendesk-pages.json`.
- **RED:** After the tests were written, an inert importable entry point allowed `.\.venv\Scripts\python.exe -m pytest -q tests/test_source_ingestion.py --tb=short` to collect and run the suite. **43 failed**. The primary traversal check expected article IDs `[101, 102]` and got `[]`. Other assertions failed because validation, paging or retry outcomes were absent.
- **Implementation:** `src/source_ingestion.py`.
- **GREEN:** The same focused command returned **43 passed**.
- **Anonymous request follow-up:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_source_ingestion.py -k omits_credentials --tb=short` first failed because a mocked client supplied a default authorization header. The same command passed after stripping default authorization and cookies per request. No live HTTP transport was used.
- **Refactor and regression:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_source_ingestion.py` and `.\.venv\Scripts\python.exe -m pytest -q` each returned **44 passed** on the final implementation. `git diff --check` passed. The approved plan specifies no separate lint tool.
- **Scope:** The source module delivers validated articles during pagination and returns source counts and failures. Group 2, batch summaries and application output checks remain pending. T009 live validation is **NOT RUN**.

## T004–T005 — Markdown normalization and publication (2026-12-20)

- **Requirement/AC:** FR-003 through FR-006 and AC-003 through AC-005 for local normalization and file output.
- **Tests and fixture:** `tests/test_article_normalization.py` and `tests/fixtures/article-content.html`.
- **RED:** With the tests written first and an inert importable entry point, `.\.venv\Scripts\python.exe -m pytest -q tests/test_article_normalization.py --tb=short` reported **11 behavior failures**. Expected headings and links were absent, filenames were wrong, and no file or failure was produced.
- **Implementation:** `src/article_normalization.py`.
- **GREEN:** The same focused command reported **11 passed**.
- **Link regressions:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_article_normalization.py -k 'unpaired_parenthesis or embedded_media' --tb=short` recorded **2 RED**, then **2 GREEN** after preserving Markdown-safe destinations and converting useful iframe media to links.
- **Failure classification regressions:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_article_normalization.py -k converter_errors --tb=short` recorded **2 RED**, then **2 GREEN**. Deep nesting and a malformed table span now surface as `NormalizationError`.
- **Title metadata regression:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_article_normalization.py -k title_markup --tb=short` recorded **1 RED**, then **1 GREEN**. JSON-quoted titles preserve the original value without emitting active HTML characters.
- **Refactor and regression:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_article_normalization.py` reported **16 passed**. The combined module run `.\.venv\Scripts\python.exe -m pytest -q tests/test_source_ingestion.py tests/test_article_normalization.py` and full offline run `.\.venv\Scripts\python.exe -m pytest -q` each reported **60 passed**. The fixture output was inspected after a focused run with `--basetemp .pytest_cache/group2-review-e06c3143`. `git diff --check` passed.
- **Scope:** Group 3, CLI acceptance and live Zendesk validation are **NOT RUN**.

## T006–T008 — Offline batch integration (2026-12-20)

- **Trace:** FR-001, FR-002, FR-005, FR-006, NFR-001 and AC-001, AC-002, AC-005, AC-006, AC-007. SC-002 verified offline. T009 and the live submission count in SC-001 remain **NOT RUN**.
- **Tests and fixtures:** `tests/test_scrape_markdown.py` reuses the Zendesk page fixture with HTTPX MockTransport and pytest temporary output directories.
- **RED:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_scrape_markdown.py --tb=short` returned **9 failures** on the inert entry point. It did not request the mocked pages or reject invalid inputs, and returned success for partial runs.
- **Implementation:** `main.py` validates the CLI and probes the destination before network access. It connects article selection to normalization and file publication with separate exception boundaries and produces one summary.
- **GREEN:** The same focused command passed **9 tests**.
- **Refactor and regression:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_scrape_markdown.py` passed **9 tests**. `.\.venv\Scripts\python.exe -m pytest -q` passed **69 tests**. `git diff --check` passed and `.\.venv\Scripts\python.exe -m pip check` found no broken requirements.
- **CLI verification without network:** `.\.venv\Scripts\python.exe main.py --help` exited 0. `.\.venv\Scripts\python.exe main.py --article-limit 0` reported an invalid positive-integer argument and had process exit 2.
- **Mixed failure evidence:** Mocked capped run selected 3 valid source records, saved 1 file and reported 3 article failures with exit 1. The validation failure happened before selection. Normalization and write failures each consumed a selected slot. The later valid article still saved, and a failed replacement retained the earlier output.
