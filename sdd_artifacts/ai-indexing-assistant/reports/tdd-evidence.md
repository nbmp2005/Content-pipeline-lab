# Feature 02 TDD evidence

## T001 — Store and configuration RED (2026-12-20)

- **Requirement and acceptance:** FR-001, NFR-001 and AC-001.
- **Test:** `tests/test_knowledge_indexing.py`, using temporary dotenv files and fake Gemini SDK calls. An inert module was added after the tests so the checks could execute before behavior existed.
- **RED:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_knowledge_indexing.py --tb=short` exited 1 with **12 failures**. Configuration, client opening and store resolution returned `None`, and expected setup errors were absent. All 12 tests ran without import or fixture errors.

## T002 — Store and configuration GREEN (2026-12-20)

- **Requirement and acceptance:** FR-001, NFR-001 and AC-001, using the unchanged T001 assertions.
- **Implementation:** `src/knowledge_indexing.py`, `requirements.txt` and `.env.sample`. Settings are validated locally before client use. The client uses the explicit API key and Developer API `v1beta`. Store lookup rejects unverified embeddings. Opening the client does not create a store. The caller can resolve an unconfigured store once its first upload is ready.
- **GREEN:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_knowledge_indexing.py --tb=short` exited 0 with **12 passed**.
- **Refactor and regression:** Clarified the store resolver documentation and reformatted the error statement. The same focused command returned **12 passed**. `.\.venv\Scripts\python.exe -m pytest -q` returned **81 passed**, including the 69 existing tests.
- **Checks:** `.\.venv\Scripts\python.exe -m pip check` found no broken requirements. `git diff --check` passed. `git check-ignore -- .env` confirmed the local secrets file is ignored, and `git ls-files -- .env` returned no tracked file. This plan specifies no additional lint tool.
- **Execution notes:** The sandboxed PyPI install could not open a network socket. The approved dependency-only retry installed the pinned versions into the ignored `.venv`. Gemini store calls stayed mocked. Live acceptance is **NOT RUN**. T003 onward remains pending.

## T003 — Upload and indexing RED (2026-12-20)

- **Requirement and acceptance:** FR-002–003, NFR-001–002 and AC-002–003.
- **RED:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_knowledge_indexing.py --tb=short` exited 1 with **15 behavior failures and 12 Group 1 passes**. With the new tests written and an inert upload entry point in place, all new tests ran and failed because no indexing result was returned. The tests use temporary Markdown, scripted SDK responses and a fake clock.

## T004 — Upload and indexing GREEN (2026-12-20)

- **Requirement and acceptance:** FR-002–003, NFR-001–002 and AC-002–003.
- **Implementation:** `src/knowledge_indexing.py` submits the original bytes once with source metadata and Gemini-managed 512/100 chunking. The per-document `IndexingResult` reports indexed, failed or unresolved, with available references and sanitized diagnostics. The SDK transport and reads use bounded timeouts.
- **GREEN:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_knowledge_indexing.py --tb=short` returned **27 passed**.
- **Follow-up RED and GREEN:** The installed SDK can raise `KeyError` when the upload acknowledgment omits the resumable URL. Adding a mocked case produced **1 failure and 27 passes** because that exception escaped. The same command then returned **28 passed** after treating it as an unresolved acknowledgment and reconciling by attempt ID without another upload.
- **Refactor and regression:** Separated local file reads from the provider write and reserved time inside the 120-second indexing window for document verification. Final focused command returned **28 passed**. `.\.venv\Scripts\python.exe -m pytest -q` returned **97 passed**. `git diff --check` and `.\.venv\Scripts\python.exe -m pip check` passed.
- **Scope:** All provider behavior was mocked. No live uploads, changes to billing, or changes to `main.py`. T005 onward remains pending.

## T005 — Pipeline integration RED (2026-12-20)

- **Requirement and acceptance:** FR-003–004, NFR-001 and AC-001, AC-003–004.
- **RED:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_scrape_markdown.py --tb=short` returned **5 failures and 10 passes**. The five new pipeline cases reached the entry point and exited with code 2 because `--index` did not exist. Scrape-only cases passed. Both the source transport and the Gemini boundary were mocked.

## T006 — Pipeline integration GREEN (2026-12-20)

- **Implementation:** `main.py` adds opt-in indexing, validates configuration before source requests, submits only Markdown saved by this run, and reports separate source and indexing outcomes. A provider-wide denial stops further writes.
- **GREEN and regression:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_scrape_markdown.py --tb=short` returned **15 passed**. `.\.venv\Scripts\python.exe -m pytest -q tests/test_scrape_markdown.py tests/test_knowledge_indexing.py` returned **43 passed**.

## T007 — Assistant verification RED (2026-12-20)

- **Requirement and acceptance:** FR-005 and AC-005.
- **RED:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_assistant.py --tb=short` returned **9 failures**. After adding the tests, an inert query function returned `None` for every case. The mocked generation responses and document records were built successfully.

## T008 — Assistant verification GREEN (2026-12-20)

- **Implementation:** `src/assistant.py` sends the exact assignment prompt and one File Search tool. It checks citations against the selected store's active documents and the response grounding. Missing or ambiguous provenance yields the limitation message. An overlong verified reply is reduced to links to the supporting articles.
- **GREEN and refactor:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_assistant.py --tb=short` returned **9 passed** before and after the refactor. Generation and document listing were mocked.

## T009 — Offline verification and documentation (2026-12-20)

- **Verification:** `.\.venv\Scripts\python.exe main.py --help` displayed `--index` and the existing flags. `.\.venv\Scripts\python.exe -m pytest -q` returned **112 passed**. `.\.venv\Scripts\python.exe -m pip check` found no broken requirements, and `git diff --check` exited 0.
- **Documentation:** `README.md` explains local setup, the opt-in run, managed chunking, and when confirmed chunk counts are unavailable.
- **Live boundary:** T010 is **NOT RUN**. There were no live API calls, uploads, billing changes, or AI Studio acceptance checks in this session.

## T010 — Inline citation verification

- **Requirement and acceptance:** FR-005 and AC-005. Gemini returned an inline link to the canonical article while the helper expected a literal `Article URL:` line. The saved response reproduced the fallback.
- **RED:** `.\.venv\Scripts\python.exe -m pytest -q tests/test_assistant.py --tb=short` returned **2 failures and 9 passes**. One valid inline citation was rejected, and an unrelated inline article link was retained next to a valid citation line.
- **GREEN:** The same command returned **11 passed** after verifying inline links against grounded active-document URLs and emitting canonical citation lines when absent. `src/assistant.py` and `tests/test_assistant.py` contain the change.
- **Regression:** `.\.venv\Scripts\python.exe -m pytest -q` returned **114 passed** and `git diff --check` passed. Offline replay of the captured response preserved the answer and added one verified citation line. No second generation request was made.

## T010 — Provider-wide stop before submission

- **RED:** `python -m pytest -q tests/test_scrape_markdown.py -k provider_wide --tb=short` returned **2 failed, 2 passed** because the batch continued uploads on `429` and `503`. `python -m pytest -q tests/test_knowledge_indexing.py -k quota_or_unavailable --tb=short` returned **4 failed** because the uploader continued verification reads.
- **GREEN:** The same commands returned **4 passed each** after sharing the provider-wide stop codes between the batch and uploader. A quota or unavailable response preserves its status and stops further requests for the batch. Unconfirmed writes remain unresolved.
- **Regression:** `python -m pytest -q` returned **121 passed** before the live submission batch. [Live results](implementation-notes.md#t010--patched-live-answer-and-submission-batch)
