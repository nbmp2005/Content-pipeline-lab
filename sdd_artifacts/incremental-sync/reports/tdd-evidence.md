# Feature 03 offline TDD evidence

**2026-12-20 · T001–T011 complete.** Commands below use the repository's Python 3.12 virtual environment. Provider and source requests were mocked.

| Tasks | Command | RED before implementation | GREEN and regressions |
| --- | --- | --- | --- |
| T001–T002 · Hash and manifest | `python -m pytest -q tests/test_incremental_sync.py --tb=short` | 6 failures. The inert setup produced no hash or usable manifest and admitted invalid state and a second writer. | 6 passed after hashing, schema validation, locking and atomic publication. |
| T003–T004 · Inventory and classification | `python -m pytest -q tests/test_incremental_sync.py --tb=short` | 3 failures and 6 passes. The inert inventory returned no documents and accepted unknown or incomplete inventories. | 9 passed. Verified a reviewed seed and conservative handling of existing documents with no confirmed hash. |
| T005–T006 · Upload preparation and confirmed add | `python -m pytest -q tests/test_knowledge_indexing.py tests/test_incremental_sync.py --tb=short` | 4 failures and 41 passes. The uploader did not accept the preallocated attempt/snapshot and the sync entry point did not report outcomes or enforce publication. | 45 passed. The manifest pending write precedes submission, and the operation reference is persisted before polling. |
| T007–T008 · Replacement and restart | `python -m pytest -q tests/test_incremental_sync.py --tb=short` | 7 failures and 14 passes. Replacement and restart paths returned unresolved without performing verifiable transitions. | Combined sync and indexing suite passed 54 tests. Later focused checks each produced one RED for omitted operation-reference recovery or quota status. After their fixes, replay recovered the active document and preserved the provider-wide stop signal without exposing a provider message. |
| T009–T010 · CLI integration | `python -m pytest -q tests/test_scrape_markdown.py --tb=short` | 4 failures and 18 passes because the CLI did not recognize `--sync`. A focused follow-up showed the missing run identity and UTC timestamps. | Focused CLI check passed after adding timing evidence. Final combined sync, indexing and pipeline suite passed **78 tests**. |
| T011 · Offline acceptance | `python main.py --help`, `python -m pytest -q`, `git diff --check` | Documentation and regression gate. | CLI help showed the planned flags, all **149 tests** passed, and whitespace checks passed. |

Final tests confirm a fixture run with one add, one update and one skip, followed by a second run with three skips, no uploads, and no retirements. Tests also cover atomic publication failure, lock contention, ambiguous attempts, capped or incomplete discovery, and persisted provider-wide stops. T012 is **NOT RUN**.
