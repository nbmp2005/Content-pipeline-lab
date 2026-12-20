# Incremental Sync test plan

Use pytest, temporary state and output directories, the existing HTTPX fixture transport, and a fake Gemini SDK client. Use fixed source timestamps and deterministic attempt IDs. Stub the clock if polling is exercised. Unit and routine integration tests use no credentials or network. Record behavioral RED, GREEN and refactor evidence in `reports/tdd-evidence.md` when implementation begins.

| Group | Offline verification | Separately authorized live acceptance |
| --- | --- | --- |
| 1. Persistent State & Change Detection | `tests/test_incremental_sync.py` covers a SHA-256 fixture, title/URL/body changes, timestamp-only skips, restart persistence, store scope mismatch, and vetted baseline versus unresolved 31-document inventory. Simulate failed publication and lock contention. FR-001–002, NFR-001, AC-001–002. | A read-only inventory may confirm identity and active status. An adoption check additionally needs reviewed exact upload evidence. |
| 2. Delta Upload & Replacement | Extend `tests/test_incremental_sync.py` and `tests/test_knowledge_indexing.py`. Assert pending publication precedes upload, the same byte snapshot and attempt ID reach Gemini, and the old version remains until the new one is active. Test interruption before the upload response, after activation, around retirement and before final commit. Include ambiguous lookups, safe no-effect failures, unauthorized retirement, repeated attempts, and provider-wide stop conditions. FR-003–004, NFR-001, AC-003–004. | In a disposable store, an expressly authorized check may prove activation before deletion and confirm the exact old document is absent. Existing submission documents are excluded from that check. |
| 3. Pipeline Integration & Validation | Extend `tests/test_scrape_markdown.py` for CLI defaults, mutual exclusion, verified new/changed/unchanged counts, zero writes on an unchanged second run, and nonzero exit for failed or unresolved work. Test stale local files, capped/incomplete scans, preservation of unseen articles, and reconciliation without double-counting. FR-005–006, NFR-002, AC-005–006, SC-001. | One-shot evidence records command, exit status, counts and observed provider outcomes. Deployment and the screenshot remain separate. SC-002. |

```powershell
python -m pytest -q tests/test_incremental_sync.py tests/test_knowledge_indexing.py tests/test_scrape_markdown.py
python -m pytest -q
```

Follow the three groups in order, with each focused test written before its paired behavior change. The focused command applies once the new test file exists. Current planning records no live results.
