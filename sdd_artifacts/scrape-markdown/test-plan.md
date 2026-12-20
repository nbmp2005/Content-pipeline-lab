# Test plan

Run focused offline tests through `python -m pytest -q`. Exercise the actual normalization library, use HTTPX `MockTransport` for requests, pytest `tmp_path` for output, fixture timestamps, and a recorded sleep function with no real waiting. Use a fixed clock only for time-sensitive behavior. Normal tests make no external requests.

| Coverage | Level | Observable verification |
| --- | --- | --- |
| FR-001, FR-002 · AC-001, AC-002 | Mocked integration and CLI validation | Assert exact request order, terminal and empty terminal pages, duplicate and locale filtering, invalid limits with zero requests, and cap exhaustion without further paging. Include a selected article that fails normalization and still consumes its slot. |
| FR-003, FR-005 · AC-003 | Offline round trip | Same-title articles with distinct IDs create distinct paths. Compare original provenance including optional values. Assert the visible canonical `Article URL:` line. |
| FR-004, FR-005, NFR-001 · AC-004 | Unit plus filesystem | Use representative HTML with headings, lists, meaningful table, code and chrome. Check relative path/query, bare fragment, unsafe links, and repeated conversion yielding identical bytes. Assert preserved code indentation and text. |
| FR-003–006 · AC-005 | Mocked batch and filesystem | Invalid metadata, blank body, unusable converted output and simulated write/replace error report failed stage/key. Confirm that independent output remains, no partial file is counted, and a prior target survives a replacement error. |
| FR-006 · AC-006 | Mocked listing and batch | Simulate timeout, retriable 5xx, throttling with a valid delay, too-long delay, exhaustion, invalid page and cursor, and non-retryable error. Assert bounded request attempts, recorded sleeps, accurate summary/exit status and survival of earlier saves. |
| NFR-001 · AC-007 | Verification evidence | Capture actual RED, GREEN and refactor/regression results per behavior change. Record exact commands under feature reports. |
| SC-001 | Explicit live acceptance | Run the public listing into a fresh directory and reconcile the run's saved count with at least 30 valid Markdown outputs and retained metadata. Provider smoke is outside this feature. |

Test-first order follows the [plan sequence](plan.md#constitution-and-sequence). Suggested groups are source behavior, normalization/output, then the offline batch path. Run the complete offline suite and `git diff --check` before reporting completion.
