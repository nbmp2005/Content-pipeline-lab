---
name: sdd-tdd
description: "Implement one approved OptiBot task using a verifiable Red-Green-Refactor loop, writing a failing behavior test before production changes and recording exact test evidence."
---

# SDD TDD — Red, Green, Refactor

## Input and required reading

Argument must identify a task ID and feature, e.g. `$sdd-tdd T014` or `$sdd-tdd article-ingestion T014`.

Read:

1. `AGENTS.md`
2. `sdd_artifacts/<feature>/tasks.md` and exact task entry
3. `spec.md` and referenced FR/AC
4. `plan.md`, `test-plan.md`, relevant contract(s), data model and quickstart
5. relevant KB module/flow/contract/ADR and `CONTRIBUTING.md`
6. existing source/tests and recent test results

Stop if the task is missing, dependencies are incomplete, or no approved acceptance criterion can be identified.

## Gate 0 — define the task boundary

Record: task ID; requirement/AC; expected observable behavior; allowed files; dependencies; test layer; exact commands. Inspect `git status`. Do not change files outside the task unless the user approves.

## RED — test first

1. Choose unit test for deterministic transformation/hash/decision logic; mocked integration test for external client orchestration; opt-in live smoke test only if separately authorized.
2. Create/update the test under `tests/` using the planned test layout. Use small synthetic fixtures under `tests/fixtures/`.
3. Include normal path and a relevant boundary/error path where appropriate.
4. Run the exact focused test command and capture output.
5. Confirm failure is caused by missing/incorrect expected behavior. A syntax error, missing dependency, broken test fixture or import failure is not valid RED evidence; fix test setup first.
6. If the test already passes, inspect existing behavior and test adequacy. Do not force a false RED.

## GREEN — minimal implementation

1. Implement the smallest change in the exact planned `src/` path.
2. Do not change assertions to fit the implementation.
3. Run the same focused test command.
4. If failing, diagnose and fix implementation while keeping the expected behavior unchanged.

## REFACTOR

1. Improve naming, separation, duplication, type clarity and error handling without changing behavior.
2. Rerun focused tests after meaningful changes.
3. Run the whole relevant test module and agreed regression suite.
4. Run project lint/format/type checks recorded in `plan.md`.
5. Inspect `git diff` and `git diff --check`.

## OptiBot test boundaries

- Zendesk: mock HTTP responses for pagination, missing fields, 429/5xx, timeout and malformed JSON.
- Normalization: test heading/list/link/code/table preservation and removal of irrelevant page chrome.
- Hash/sync: test stable serialization, new/changed/unchanged content, duplicate identity, partial remote failure, state commit ordering and restart safety.
- Provider adapter: mock upload/index/delete/retrieval status and error lifecycle.
- Assistant: test prescribed prompt configuration, source URL preservation, citation mapping and unsupported-question fallback. Use mocked retrieval for unit tests.
- Chunking: distinguish application-generated chunks from provider-reported counts; test metadata preservation and no accidental oversize/double chunking where applicable.
- Deployment: test one-shot entrypoint and exit code locally; do not deploy without approval.

## Required evidence record

Create `sdd_artifacts/<feature>/reports/` if needed. Append a concise record to `sdd_artifacts/<feature>/reports/tdd-evidence.md`:

```markdown
### T014 — <task title>
- Requirement/AC:
- Test added/changed:
- RED command/result/reason:
- Implementation files:
- GREEN command/result:
- Refactor/regression command/result:
- Lint/type command/result:
- Deviations/blockers:
- Date:
```

Do not claim RED evidence based on current test status or memory; record the actual observed run. If a test cannot be run, say `NOT RUN` and leave the task incomplete.

## Completion

Report the exact test commands and counts, files changed, evidence record path, any remaining risk, and whether the task can be marked `[X]`. Do not start the next task automatically unless the caller explicitly asks for a sequence.
