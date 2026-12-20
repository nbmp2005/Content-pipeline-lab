# Feature 02 test plan

Before production changes for each group, write the focused pytest test, observe the expected behavioral RED, implement the smallest change, and record GREEN and regression results in `reports/tdd-evidence.md` when implementation begins. Use dummy environment values, a temporary `.env` and output directory, Feature 01 fixtures and HTTPX mock transport, and a fake Gemini client with scripted operation and document responses. Stub polling time and sleep to exercise deadlines without real delays.

| Group | Offline verification | Live verification |
| --- | --- | --- |
| 1. Store and configuration | `tests/test_knowledge_indexing.py` checks process-env precedence, create versus reuse, wrong embedding model, missing credentials, and sanitized provider denial. FR-001, NFR-001, AC-001. | Confirm the isolated configured store's returned identity and embedding model as part of the capped integration run. |
| 2. Upload and indexing | Same file checks input bytes, source metadata and 512/100, operation-to-document lookup, unique matching by attempt ID, active/failed/pending/unknown, missing versus actual chunk count including zero, and no duplicate write after an ambiguous result. FR-002–003, NFR-001–002, AC-002–003. | Confirm real `STATE_ACTIVE`, source provenance, file counts and available chunk evidence for the capped batch. |
| 3. Assistant and pipeline integration | Extend `tests/test_scrape_markdown.py` to verify preservation of scrape-only behavior, limit, stale-file exclusion, mixed outcomes, summaries and exit codes. Add `tests/test_assistant.py` for exact prompt, the selected File Search store, grounded canonical citations, citation limits and no-evidence fallback. The fake verifies behavior around the model; live review verifies semantic correctness. FR-003–006, AC-004–006. | Confirm the YouTube article is active, ask the exact question in AI Studio and review the response and citation against the guide. Capture the screenshot. For submission, verify at least 30 distinct fresh saves and count confirmed indexed documents separately. |

```powershell
python -m pytest -q tests/test_knowledge_indexing.py tests/test_assistant.py tests/test_scrape_markdown.py
python -m pytest -q
```

The focused command applies once the new test files exist. Normal CI uses no network, real credentials, or live provider writes. Opt-in live acceptance records commands, exit status, discovery and per-stage counts, and separately records whether the screenshot passed. Stop before a larger run if the small run fails or would require billing. [Success criteria](spec.md#data-dependencies-and-success)
