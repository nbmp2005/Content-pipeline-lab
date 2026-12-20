# Scrape & Markdown Group 1

- **Tasks executed:** T001–T003 only. The source module validates article records, delivers them in page order and returns discovery status. Group 2 awaits review.
- **What worked:** HTTPX MockTransport and a recorded wait function exercised real request construction and retry decisions without contacting Zendesk or sleeping.
- **Failures and root causes:** The system default was Python 3.10. An ignored workspace-local Python 3.12 environment matched the plan. The credential regression test showed that disabling HTTPX auth alone still left default authorization headers and cookies on prepared requests. The source module now removes both.
- **Verification:** Initial RED was 43 failing tests against the inert entry point, followed by 43 passing. The additional credential test failed then passed. Final focused and full offline suites each passed 44 tests. [Recorded commands](../../sdd_artifacts/scrape-markdown/reports/tdd-evidence.md)
- **Deviations and assumptions:** Installing the planned Python version required a temporary bootstrap tool. Runtime dependencies remain the three approved libraries. Listing completion describes cursor termination, while article-validation failures are counted separately for the later batch exit decision.
- **Reliability and security:** Restrict cursor requests to the public English listing, track repeated cursors in memory, and avoid retrying before a server-requested delay. Pass article bodies through as untrusted data and retain completed article callbacks when a later page fails.
- **KB and ADR impact:** The implementation follows the approved source contract and retry policy. No KB or ADR amendment is needed.
- **Remaining work:** Normalization, file publication, batch execution and authorized live submission checks remain pending. No blocker to reviewing Group 1.

## Group 2 — T004–T005

- **Tasks executed:** Added offline tests, then implemented article normalization and Markdown publication as separate operations.
- **What worked:** A synthetic rich article made structure, metadata, deterministic bytes, and output failures inspectable without a network request.
- **Failures and root causes:** Default Markdown link syntax broke a URL containing a space and unpaired parenthesis. Discarding an iframe also removed its meaningful destination. Both have regression tests. Deep nesting and oversized table span values exposed library errors now mapped to the normalization error boundary.
- **Test evidence:** 16 focused and 60 combined tests passed after the recorded RED runs. [Commands and outcomes](../../sdd_artifacts/scrape-markdown/reports/tdd-evidence.md)
- **Deviations and assumptions:** No dependency additions. The caller prepares the output directory. Conversion raises `NormalizationError` and publication propagates `OSError`, so the batch can classify failures independently.
- **Security and reliability:** Untrusted active markup is removed or reduced to a link and is never requested during conversion. Temporary-file replacement preserves the previous article when publication fails.
- **KB and ADR impact:** No amendments needed.
- **Remaining work:** Group 3 and live submission evidence are pending review.

## Group 3 offline slice — T006–T008

- **Tasks executed:** Wrote mocked CLI tests, implemented batch integration and verified the offline suite. T009 remains pending.
- **What worked:** Injecting HTTPX MockTransport let the tests exercise the real source, normalization, and file output path without live requests or a second application design.
- **Failures and root causes:** The inert CLI returned success before fetching, saving or validating. The initial nine behavioral checks caught the missing contract.
- **Test evidence:** Nine focused and 69 full offline tests passed after the recorded RED run. Process-level help and invalid-limit checks also passed. [Commands and outcomes](../../sdd_artifacts/scrape-markdown/reports/tdd-evidence.md)
- **Deviations and assumptions:** No dependency or approved-plan changes. The output directory is probed locally before discovery. Reasons and counts are separate from article bodies.
- **Security and reliability:** File and normalization errors are isolated per article. Successful earlier writes survive later source failures. Normal tests never invoke the live transport.
- **KB and ADR impact:** No amendments needed.
- **Remaining work:** Review the offline implementation. Live acceptance requires separate authorization. AI indexing remains outside this feature.

## T009 — Live validation and full public corpus

- **Tasks executed:** Ran the offline suite, 3-article smoke test, 35-article submission run, uncapped English corpus run, and a four-article source comparison.
- **What worked:** Fresh directories and the CLI summary made it possible to reconcile each saved count with valid new Markdown files.
- **Failures and root causes:** An initial shell command used unsupported PowerShell path syntax. The corrected preflight succeeded before live execution. The live runs and output checks had no failures.
- **Test evidence:** 69 offline tests passed. Live runs saved 3, 35, and 399 files with exit 0. [Commands, results and representative checks](../../sdd_artifacts/scrape-markdown/reports/implementation-notes.md#t009--live-acceptance-and-full-english-corpus-2026-12-20)
- **Deviations and assumptions:** Corpus size is a live snapshot. No application or dependency changes were needed.
- **Security and reliability:** The live work used public read-only GETs. The full output directory started with no Markdown. Reconversion of four public records matched their saved bytes.
- **KB and ADR impact:** No amendments needed. The generated corpus is available under `data/articles/`.
- **Remaining work:** Scrape & Markdown validation is complete. AI indexing remains outside this session.
