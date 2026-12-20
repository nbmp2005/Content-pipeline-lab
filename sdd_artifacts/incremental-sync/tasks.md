# Feature 03 — Incremental Sync tasks

**Status** Approved · T001–T011 complete · T012 isolated live validation passed · [Live evidence](reports/implementation-notes.md) · [Specification](spec.md) · [Technical plan](plan.md) · [Manifest contract](contracts/sync-manifest.md) · [Test plan](test-plan.md)

## Group 1 — Persistent State & Change Detection

**Purpose and exit** Compare saved articles deterministically and load one valid, locked manifest per store. Existing documents enter the baseline only with verified upload provenance.

- [x] **T001** [FR-001, NFR-001 / AC-001, AC-004] Create `tests/test_incremental_sync.py` with temporary manifests and normalized Markdown fixtures. Cover the expected SHA-256 digest, title/URL/body changes, timestamp-only skips, store and schema validation, atomic publication failure, and lock contention. Dependencies: none. Run `python -m pytest -q tests/test_incremental_sync.py`. Complete when the missing hash or state behavior produces valid RED.
- [x] **T002** [FR-001, NFR-001 / AC-001, AC-004] Create `src/incremental_sync.py` with the hash projection, manifest validation, atomic publication and a nonblocking per-store lock. Update `.gitignore` for the planned state files. Depends on T001. Run `python -m pytest -q tests/test_incremental_sync.py` for GREEN and `git diff --check`. Complete when restart preserves readable state and a second writer is rejected before writes.
- [x] **T003** [FR-001–002 / AC-001–002] Extend `tests/test_incremental_sync.py` with mocked store inventories. Cover known new, changed and unchanged articles, a reviewed baseline seed, 31 active documents with unknown hashes, ambiguous matches, and incomplete or unidentifiable inventory. Depends on T002. Run `python -m pytest -q tests/test_incremental_sync.py`. Complete when the new baseline and classification checks show behavioral RED.
- [x] **T004** [FR-001–002 / AC-001–002] Extend `src/incremental_sync.py` to classify by locale and article ID using the confirmed hash plus complete inventory. Check a reviewed seed's scoped active reference, preserve existing unknown versions as unresolved, and block unsafe new writes when inventory cannot rule out a duplicate. Depends on T003. Run `python -m pytest -q tests/test_incremental_sync.py` for GREEN and prior-group regression.

## Group 2 — Delta Upload & Replacement

**Purpose and exit** Upload the exact hashed bytes once per attempt, confirm availability, and replace an old version only after authorization and activation. Recover from interrupted writes without duplicating uploads.

- [x] **T005** [FR-003–004, NFR-001 / AC-003–004] Extend `tests/test_knowledge_indexing.py` and `tests/test_incremental_sync.py`. Verify the byte snapshot and caller-assigned attempt ID reach Gemini, pending publication precedes upload, and a new article commits only after `STATE_ACTIVE`. Cover publication failure, unresolved upload, and the legacy uploader defaults. Depends on T004. Run `python -m pytest -q tests/test_knowledge_indexing.py tests/test_incremental_sync.py`. Complete when new upload-order and commit checks show behavioral RED.
- [x] **T006** [FR-003–004, NFR-001 / AC-003–004] Extend `src/knowledge_indexing.py` to accept the caller's snapshot and attempt ID while preserving existing defaults. Wire the pre-upload pending write and confirmed-add transition in `src/incremental_sync.py`. Depends on T005. Run `python -m pytest -q tests/test_knowledge_indexing.py tests/test_incremental_sync.py` for GREEN. Complete when unresolved attempts keep their references and confirmed entries reflect only verified additions.
- [x] **T007** [FR-003–004, NFR-001 / AC-003–004] Extend `tests/test_incremental_sync.py` with scripted replacement and recovery cases. Exercise denied retirement, failed indexing, lost acknowledgments, partial or ambiguous inventory, and interruption before the upload response, after activation, around retirement and before commit. Depends on T006. Run `python -m pytest -q tests/test_incremental_sync.py`. Complete when unsafe or missing replacement/recovery behavior shows RED.
- [x] **T008** [FR-003–004, NFR-001 / AC-003–004] Extend `src/incremental_sync.py` and the relevant Gemini status and retirement calls in `src/knowledge_indexing.py`. Reconcile saved references or a unique attempt ID, confirm the distinct replacement is active, persist `retirement_prepared`, and verify the scoped old document is absent before publishing the replacement. Preserve the old confirmed entry and pending evidence on failure. A missing or ambiguous match cannot authorize another upload. Depends on T007. Run `python -m pytest -q tests/test_incremental_sync.py tests/test_knowledge_indexing.py` for GREEN and regression.

## Group 3 — Pipeline Integration & Validation

**Purpose and exit** Expose one-shot sync through `main.py` with truthful counts. Two identical offline fixture runs must show zero uploads on the second run. Live provider evidence has a separate approval gate.

- [x] **T009** [FR-005–006, NFR-001–002 / AC-005–006, SC-001] Extend `tests/test_scrape_markdown.py` with mocked CLI cases for `--sync`, explicit store, flag conflicts, current-run saves, partial discovery, provider-wide stops, and repeat-run counts. Assert that scrape-only and `--index` keep their behavior. Depends on T008. Run `python -m pytest -q tests/test_scrape_markdown.py`. Complete when the new mode and reporting assertions show behavioral RED.
- [x] **T010** [FR-005–006, NFR-001–002 / AC-005–006, SC-001] Update `main.py` to connect existing scrape and save stages to the sync module, with `--state-dir` and explicit `--allow-replacement`. Report discovered, added, updated, skipped, failed, unresolved, not attempted and confirmed indexed counts with scan and exit status. Preserve unseen state for partial scans and retain provider-wide stop handling. Depends on T009. Run `python -m pytest -q tests/test_scrape_markdown.py tests/test_incremental_sync.py tests/test_knowledge_indexing.py` for GREEN. Complete when repeated unchanged content causes no writes and failed or unresolved work exits nonzero.
- [x] **T011** [FR-001–006, NFR-002 / AC-001–006, SC-001–002] Update `README.md` with one-shot sync setup, local state, and replacement authorization. Record exact evidence in `sdd_artifacts/incremental-sync/reports/tdd-evidence.md`. Depends on T010. Run `python main.py --help`, `python -m pytest -q`, and `git diff --check`. Complete when the documented flags match the CLI and the offline suite passes.
- [x] **T012** [FR-002–006, NFR-001–002 / AC-002–006, SC-002] Collect opt-in provider evidence and record it in `sdd_artifacts/incremental-sync/reports/implementation-notes.md`. Depends on T011 and separate authorization for the exact store and actions. Run the capped command below, inspect the confirmed provider state and counts, and repeat only within the authorized scope. Complete when observed outcomes and any remaining live blockers are recorded. Use a disposable store for any authorized replacement check.

```powershell
python main.py --sync --article-limit 3 --output-dir data/articles-sync-smoke --state-dir state
```

If replacement is separately authorized for the disposable store and a verified changed version is available, run the same command with `--allow-replacement`. Verify the active replacement and absence of the exact old document. Leave the 31 submission documents untouched unless a separate, authorized review establishes their baseline evidence. An unchanged repeat must report zero uploads. AI Studio screenshot, source-removal deletion, Docker and scheduling remain outside these tasks.

## Coverage and order

| Requirements | Acceptance | Tasks |
| --- | --- | --- |
| FR-001 | AC-001 | T001–T004 |
| FR-002 | AC-002 | T003–T004, T012 |
| FR-003 | AC-003 | T005–T008, T012 |
| FR-004, NFR-001 | AC-003–004, AC-006 | T001–T002, T005–T010, T012 |
| FR-005–006, NFR-002 | AC-005–006, SC-001–002 | T009–T012 |

**Execution order** T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010 → T011 → T012. T001–T011 are the offline MVP path. T012 is gated provider validation, with no extra-credit tasks planned.

**Definition of done** For each behavior change, record behavioral RED before implementation, then GREEN from the same test and passing focused regressions after refactor. Use temporary files and mocks for CI. Mark the task complete only with its required evidence. Live Zendesk or Gemini calls, destructive provider operations and paid actions require separate explicit authorization.
