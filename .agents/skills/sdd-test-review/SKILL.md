---
name: sdd-test-review
description: "Independently review OptiBot tests for FR/AC coverage, meaningful behavior assertions, isolation, failure cases and real TDD evidence. Produce a prioritized review report without silently changing production code."
---

# SDD Test Review

## Required inputs

Read:

1. `AGENTS.md`
2. `sdd_artifacts/<feature>/spec.md`, `checklists/requirements.md`, `plan.md`, `test-plan.md`, `tasks.md`
3. all relevant `sdd_artifacts/<feature>/contracts/`
4. `sdd_artifacts/<feature>/reports/tdd-evidence.md` and `sdd_artifacts/<feature>/reports/implementation-notes.md` if present
5. `src/` files covered by the feature
6. `tests/` relevant test modules and fixtures
7. `kb/CONSTITUTION.md`, `kb/CONTRIBUTING.md`, relevant module contract

## Review dimensions

1. **Traceability:** Map every FR/AC to named tests; identify requirements without tests and tests without requirements.
2. **Behavioral quality:** Assert externally meaningful result/state/error; do not rely only on private method calls or exact implementation details.
3. **Boundary/failure coverage:** empty/malformed HTML, missing metadata, pagination, duplicate IDs, 429/5xx/timeout, provider upload/index/delete failure, partial sync, retry, restart persistence, unsupported question and citation mismatch.
4. **TDD evidence:** Verify recorded RED happened before implementation and failed for the expected behavior. Current passing test output alone does not prove TDD order.
5. **Isolation:** unit tests never call live Zendesk/provider/hosting APIs; use mocks and deterministic fixtures.
6. **Determinism:** fixed clocks, temporary directories, stable fixture data, no unnecessary sleeps or external state.
7. **Security/privacy:** no real keys, account IDs, private screenshots or personal data in fixtures/logs.
8. **Maintainability:** clear names, focused tests, useful assertion messages; avoid brittle snapshots as sole evidence.
9. **Coverage interpretation:** report line/branch coverage if available but do not treat a percentage as proof of requirement coverage.
10. **Test commands:** verify the commands in test plan and tasks match the repository tooling.

## Required output

Create `sdd_artifacts/<feature>/reports/` if needed and write `sdd_artifacts/<feature>/reports/test-review.md` with:

- review date and scope/files read;
- summary status: `PASS`, `PASS WITH GAPS`, or `FAIL`;
- FR/AC-to-test traceability matrix;
- findings table with ID, severity, test/file, requirement, evidence, impact and recommendation;
- invalid/missing TDD evidence;
- isolation/determinism/security assessment;
- exact commands run and actual results (or NOT RUN);
- prioritized remediation tasks.

## Rules

- Review is report-first. Do not rewrite tests or production code without user approval.
- Do not infer tests passed if commands were not run.
- Do not fabricate coverage numbers.
- Distinguish test defects from product defects.
- If the suite is failing, provide the smallest reproducible failure and affected AC.
