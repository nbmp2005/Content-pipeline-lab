# Scrape & Markdown tasks

**Status:** T001–T009 complete. Live acceptance passed with 35 fresh files. The full English corpus run saved 399 files. [TDD evidence](reports/tdd-evidence.md) · [Live results](reports/implementation-notes.md#t009--live-acceptance-and-full-english-corpus-2026-12-20)
**Inputs:** [Specification](spec.md) · [Technical plan](plan.md) · [Source contract](contracts/source-listing.md) · [Markdown contract](contracts/markdown-output.md) · [Test plan](test-plan.md) · [Quickstart](quickstart.md)

Use the approved Python batch design. Paths for application code, dependencies, tests, fixtures, reports and generated data below are **planned files**. Commands assume the Python 3.12 virtual environment from the quickstart is active. Keep the work to these three areas. AI indexing, assistant configuration, incremental synchronization, persistent state and deployment remain outside this feature.

## 1. Source ingestion, pagination and error handling

**Purpose.** Select valid, distinct public `en-us` articles, including capped and full-corpus runs. Handle page and record errors without account credentials.

- [x] **T001** [NFR-001/AC-007] **Set up the local test environment.** Create `requirements.txt` with the approved runtime libraries and `requirements-dev.txt` with the runtime dependencies and pytest. Depend on task approval. In the Python 3.12 virtual environment, verify with `python -m pip install -r requirements-dev.txt`, `python -m pip check`, and `python -m pytest --version`. Complete when resolved versions and successful commands are recorded. This setup task has no production behavior to test.
- [x] **T002** [FR-001/FR-002/FR-003/FR-006, AC-001/AC-002/AC-003/AC-005/AC-006] **Write the offline source tests.** Create `tests/test_source_ingestion.py` and `tests/fixtures/zendesk-pages.json`. Depend on T001. Use HTTPX MockTransport and recorded waits to check exact cursor traversal and termination, duplicate and locale filtering, cap selection, metadata retention and rejection, bounded retry and cursor/page errors. Expected RED is missing source behavior such as failing to return fixture records in listing order. Run `python -m pytest -q tests/test_source_ingestion.py` and record a behavior failure before implementing.
- [x] **T003** [FR-001/FR-002/FR-003/FR-006, AC-001/AC-002/AC-003/AC-005/AC-006] **Implement source listing and validation.** Create or complete `src/source_ingestion.py` using the approved public REST listing, source contract, distinct-key handling and bounded retry policy. Depend on T002. Use `$sdd-tdd T003`. Replay `python -m pytest -q tests/test_source_ingestion.py` for GREEN and after refactoring. Complete when the offline request sequence, source values, counts and failure outcomes match the fixtures.

**Exit and manual check.** Run `python -m pytest -q tests/test_source_ingestion.py`. Review the mocked requests and waits in the tests to confirm that a capped run stops requesting pages and an exhausted retry reports incomplete discovery.

## 2. HTML cleanup, Markdown conversion and file output

**Purpose.** Produce one deterministic, citation-ready Markdown file per successful article and preserve earlier files when a write fails.

- [x] **T004** [FR-003/FR-004/FR-005/FR-006, AC-003/AC-004/AC-005] **Write conversion and file tests.** Create `tests/test_article_normalization.py` and `tests/fixtures/article-content.html`. Depend on T003. Cover headings, lists, a meaningful table, code whitespace, removable chrome, relative and fragment links, same-title records with different IDs, optional metadata, repeated output bytes and a simulated write or replace failure. Expected RED is missing normalized output or failed content and metadata assertions. Run `python -m pytest -q tests/test_article_normalization.py` and record RED before implementation.
- [x] **T005** [FR-003/FR-004/FR-005/FR-006, AC-003/AC-004/AC-005] **Implement normalization and publication.** Create or complete `src/article_normalization.py`. Use the approved parser and converter, record the visible canonical `Article URL:`, and write `en-us-<article-id>.md` through the planned temporary-file replacement. Depend on T004. Use `$sdd-tdd T005`. Replay `python -m pytest -q tests/test_article_normalization.py` for GREEN, then `python -m pytest -q tests/test_source_ingestion.py tests/test_article_normalization.py` after refactoring. Complete when repeated conversion yields identical bytes and a failed replacement leaves any prior valid file intact.

**Exit and manual check.** Run `python -m pytest -q tests/test_article_normalization.py --basetemp .pytest_cache/manual-markdown`. Open the generated Markdown under that test directory and compare it with `tests/fixtures/article-content.html`. Check the filename, `Article URL:`, rebased links, code indentation and removal of fixture ads/navigation.

## 3. Batch execution, testing and live validation

**Purpose.** Connect the two modules through the local CLI and collect evidence for honest run summaries and the 30-file submission requirement.

- [x] **T006** [FR-001/FR-002/FR-005/FR-006/NFR-001, AC-001/AC-002/AC-005/AC-006/AC-007] **Write mocked batch tests.** Create `tests/test_scrape_markdown.py` and reuse `tests/fixtures/zendesk-pages.json` and `tests/fixtures/article-content.html` where applicable. Depend on T005. Verify full and capped runs, rejected CLI input without network access, a selected record that fails normalization but uses its cap slot, accurate counts and exit status, and completed files surviving a later page error. Expected RED is absent or incorrect CLI outcome, counts or files. Run `python -m pytest -q tests/test_scrape_markdown.py` and record RED.
- [x] **T007** [FR-001/FR-002/FR-005/FR-006/NFR-001, AC-001/AC-002/AC-005/AC-006/AC-007] **Implement the batch entry point.** Create or complete `main.py` to validate arguments and the destination, connect the approved modules and emit the planned run summary and exit statuses. Depend on T006. Use `$sdd-tdd T007`. Run `python -m pytest -q tests/test_scrape_markdown.py` for GREEN, then `python -m pytest -q` after refactoring. Complete when the mocked run reports selections separately from successful saves and handles both clean and partial outcomes.
- [x] **T008** [NFR-001/AC-007/SC-002] **Verify offline acceptance.** Review `tests/test_source_ingestion.py`, `tests/test_article_normalization.py`, `tests/test_scrape_markdown.py` and the TDD record at `sdd_artifacts/scrape-markdown/reports/tdd-evidence.md`. Depend on T007. Run `python -m pytest -q` and `git diff --check`. Complete when the suite passes without live requests and the evidence includes focused RED, GREEN and refactor/regression results for T003, T005 and T007.
- [x] **T009** [FR-001/FR-003/FR-004/FR-005/FR-006, AC-003/AC-004/AC-005, SC-001] **Collect opt-in public Help Center evidence.** Depend on T008 and explicit authorization for a live run. Use `main.py` and a fresh `data/articles-submission/` output directory. Record the command, exit status, summary and verified files in `sdd_artifacts/scrape-markdown/reports/implementation-notes.md`. Run the PowerShell check below. Complete when the report reconciles the saved count with at least 30 distinct, non-empty Markdown files containing source metadata and records any failures accurately. Do not count previously generated files.

**Exit and manual check.** Run the offline suite first. After opting in, run from the repo root in PowerShell:

```powershell
if (Test-Path -LiteralPath 'data/articles-submission') { throw 'Choose a fresh output directory for submission evidence.' }
python main.py --article-limit 35 --output-dir data/articles-submission
$ingestionExit = $LASTEXITCODE
$articleFiles = @(Get-ChildItem -LiteralPath 'data/articles-submission' -Filter 'en-us-*.md' -File)
$articleFiles.Count
if ($articleFiles.Count -gt 0) {
    Get-Content -Encoding utf8 -LiteralPath $articleFiles[0].FullName -TotalCount 12
}
$ingestionExit
```

Compare the file count with the run summary. Check that the documents have a non-empty body and recoverable ID, locale, title, canonical URL and source update time. A partial exit and its failures remain visible in the report even when the saved count reaches 30. [Quickstart](quickstart.md)

## Coverage and order

| Requirement | Acceptance | Tasks |
| --- | --- | --- |
| FR-001 Public pagination | AC-001 | T002–T003, T006–T007 |
| FR-002 Limit and full mode | AC-002 | T002–T003, T006–T007 |
| FR-003 Source metadata | AC-003, AC-005 | T002–T005, T009 |
| FR-004 Markdown fidelity | AC-004, AC-005 | T004–T005, T009 |
| FR-005 File output | AC-003, AC-004, AC-005 | T004–T007, T009 |
| FR-006 Failures and recovery | AC-005, AC-006 | T002–T007, T009 |
| NFR-001 Offline test evidence | AC-001, AC-004, AC-007 | T001–T008 |
| Submission and verification | SC-001, SC-002 | T008–T009 |

**Execution order.** T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009. T001–T008 are the local implementation and offline verification path. T009 supplies mandatory submission evidence through a separately authorized live run. Extra credit is deferred.

**Definition of done.** After task approval, write each focused test before its paired production change. If a new module needs an importable entry point to observe RED, add only an inert entry point in its planned production file. A missing import, broken fixture or syntax error is insufficient RED evidence. Append RED, GREEN and refactor/regression results to `sdd_artifacts/scrape-markdown/reports/tdd-evidence.md`. Mark behavior tasks complete only after their linked checks pass. Keep normal tests offline and T009 outside CI. Until T009 runs, label live acceptance `NOT RUN`.
