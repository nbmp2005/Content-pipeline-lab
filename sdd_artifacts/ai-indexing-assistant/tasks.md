# Feature 02 — AI Indexing & Assistant tasks

**Status** Approved · T001–T009 complete · T010 API citation and submission batch passed, AI Studio screenshot pending · [Live smoke evidence](reports/implementation-notes.md) · [Approved specification](spec.md) · [Approved plan](plan.md) · [Test plan](test-plan.md) · [Indexing contract](contracts/gemini-indexing.md)

## Group 1 — Store and configuration

**Purpose and exit** Load Gemini configuration and resolve a store. Offline tests prove environment precedence, store creation/reuse, and safe failure before upload.

- [x] **T001** [FR-001, NFR-001 / AC-001] Create `tests/test_knowledge_indexing.py`. Use a temporary `.env` and fake SDK client to test environment precedence, missing credentials, lookup and embedding compatibility, deferred creation for the first eligible upload, and sanitized authorization/billing failures. Dependencies: none. Run `python -m pytest -q tests/test_knowledge_indexing.py`. Complete with behavioral RED for the missing configuration/store behavior.
- [x] **T002** [FR-001, NFR-001 / AC-001] Create `src/knowledge_indexing.py` and update `requirements.txt` and `.env.sample`. Add the approved SDK dependencies and resolve `GEMINI_API_KEY` and optional `GEMINI_FILE_SEARCH_STORE`. Use the configured compatible store or defer creation with `gemini-embedding-001` until an article is ready. An unusable configured store must fail without creating a replacement. Depends on T001. Run `python -m pytest -q tests/test_knowledge_indexing.py` for GREEN and record refactor/regression evidence.

## Group 2 — Document upload and indexing

**Purpose and exit** Upload the saved Markdown bytes and provenance, then verify document readiness. Offline tests distinguish indexed, failed and unresolved outcomes and prove that ambiguous writes are never blindly retried.

- [x] **T003** [FR-002–003, NFR-001–002 / AC-002–003] Extend `tests/test_knowledge_indexing.py` with fixture Markdown, scripted SDK responses and a fake clock. Check upload bytes, source metadata and 512/100 settings. Cover active and failed documents, bounded polling, unique attempt-ID reconciliation, ambiguous submissions, sanitized errors, and actual zero versus an unavailable chunk count. Depends on T002. Run `python -m pytest -q tests/test_knowledge_indexing.py`. Complete when new tests show behavioral RED and Group 1 tests remain green.
- [x] **T004** [FR-002–003, NFR-001–002 / AC-002–003] Extend `src/knowledge_indexing.py` with direct upload, bounded polling and lookup by document name or unique attempt ID. Confirm `STATE_ACTIVE` before counting success. Preserve available references, differentiate failures from unresolved writes, and report only provider-confirmed chunk counts. Depends on T003. Run `python -m pytest -q tests/test_knowledge_indexing.py` for GREEN and record refactor/regression evidence.

## Group 3 — Assistant and pipeline integration

**Purpose and exit** Connect scraping and upload through `main.py`, verify grounded assistant behavior offline, and collect separately authorized live evidence. The offline exit is passing regressions and updated setup instructions. Live acceptance additionally requires verified indexing and the cited AI Studio screenshot.

- [x] **T005** [FR-003–004, NFR-001 / AC-001, AC-003–004] Extend `tests/test_scrape_markdown.py` with mocked indexing. Verify scrape-only execution requires no Gemini configuration and preserves existing behavior. In `--index` mode cover invalid configuration before source work, current-run files only, the existing limit, incomplete discovery, independent save/index failures, a provider-wide denial, reconciled totals, and exit status. Depends on T004. Run `python -m pytest -q tests/test_scrape_markdown.py`. Complete when new assertions show behavioral RED and existing scraper checks remain green.
- [x] **T006** [FR-003–004, NFR-001 / AC-001, AC-003–004] Update `main.py` to add `--index` and send only paths returned by successful saves from the current run to the uploader. Preserve default scrape-only operation, the article limit, and discovery status. Report indexed, indexing failed, unresolved and not attempted separately. Continue after an article-level failure, stop provider writes on batch-wide denial, and exit nonzero on a partial or failed run. Depends on T005. Run `python -m pytest -q tests/test_scrape_markdown.py tests/test_knowledge_indexing.py` for GREEN and regression.
- [x] **T007** [FR-005 / AC-005] Create `tests/test_assistant.py`. Mock generation to verify the exact prompt, the selected File Search store as the only tool, grounded canonical citations, response limits, and the fallback when grounding is missing or ambiguous. Depends on T006. Run `python -m pytest -q tests/test_assistant.py`. Complete when the new tests show behavioral RED.
- [x] **T008** [FR-005 / AC-005] Create `src/assistant.py` with the verbatim prompt and a small SDK verification function. Validate citation URLs against active document provenance associated with retrieved grounding and use the missing-evidence fallback when that mapping cannot be verified. Depends on T007. Run `python -m pytest -q tests/test_assistant.py` for GREEN and record refactor/regression evidence.
- [x] **T009** [FR-002–005, NFR-002 / AC-002–005, SC-001] Update `README.md` with local setup, `--index`, the managed chunking settings, and the chunk-count limitation. Depends on T008. Run `python main.py --help`, `python -m pytest -q`, and `git diff --check`. Complete when help matches the documented mode, the suite passes offline, and RED, GREEN and regression evidence is recorded in `sdd_artifacts/ai-indexing-assistant/reports/tdd-evidence.md`.
- [ ] **T010** [FR-001–006, NFR-001–002 / AC-001–006, SC-002] Collect live evidence. Depends on T009 and explicit live authorization. Use the commands below with isolated stores and fresh directories. After a successful small run, verify at least 30 distinct current-run Markdown saves and report the confirmed indexed count separately. Verify article `360051014713` is active in the API-populated store. In Google AI Studio, ask exactly “How do I add a YouTube video?” and check the answer and visible canonical URL against the guide. Record commands, exit codes, stage counts, provider evidence and any blockers in `sdd_artifacts/ai-indexing-assistant/reports/implementation-notes.md`. On a successful UI check, save `sdd_artifacts/ai-indexing-assistant/reports/ai-studio-youtube.png` and link it in `README.md`. Complete only when live acceptance evidence exists.

### T010 live commands and approval gates

From the repository root in PowerShell, choose new output names if either example directory already exists. Run each batch against the intended isolated store using the [approved setup](quickstart.md). Run the second block only after the capped smoke passes and within the authorized scope.

```powershell
python main.py --index --article-limit 3 --output-dir data/articles-index-smoke
$LASTEXITCODE
```

```powershell
python main.py --index --article-limit 35 --output-dir data/articles-index-submission
$LASTEXITCODE
(Get-ChildItem -LiteralPath data/articles-index-submission -File -Filter 'en-us-*.md').Count
```

Reconcile the fresh file count with distinct article IDs in Markdown and the batch summary. Confirm indexed documents from their provider state. If the selected articles do not include the YouTube guide, verify it is active in the same API-populated store before proceeding to AI Studio. Keep live acceptance blocked if indexing, Free Tier access or store attachment fails. API-only output does not fulfill AC-006. Changes to billing, paid calls, and destructive remote operations require separate approval.

## Coverage and execution order

| Requirements | Acceptance | Tasks |
| --- | --- | --- |
| FR-001, NFR-001 | AC-001 | T001–T002, T005–T006, T010 |
| FR-002 | AC-002 | T003–T004, T009–T010 |
| FR-003, NFR-001–002 | AC-003 | T003–T006, T009–T010 |
| FR-003–004 | AC-004 | T005–T006, T009–T010 |
| FR-005 | AC-005 | T007–T010 |
| FR-006 | AC-006 | T010 |

Run **T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010**. All ten tasks are on the MVP path. Authorized T010 runs are separate from normal CI. The live assistant produced the canonical citation via the API, and the submission store contains 30 new active documents plus the active YouTube guide. The AI Studio screenshot remains open. Incremental sync and deployment belong to later features.

## Definition of done

For each behavior change, record an expected assertion failure before changing production behavior, then run the same test to prove GREEN. Refactor only with focused and relevant offline regressions passing. A broken import, syntax error or fixture failure is not valid RED. Keep credentials out of tests, docs and evidence, preserve Feature 01 defaults, and mark tasks complete only when their linked checks pass. Mark blocked live criteria explicitly.
