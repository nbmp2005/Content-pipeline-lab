---
name: sdd-tasks
description: "Break an approved OptiBot plan into small, ordered tasks with exact file paths, requirement links and test-writing tasks before every behavior-changing implementation task."
---

# SDD Tasks

## Required inputs

Read:

1. `AGENTS.md`
2. `kb/CONSTITUTION.md`, `kb/ARCHITECTURE.md`, `kb/MODULES.md`, relevant module/flow/contract files and `kb/CONTRIBUTING.md`
3. `sdd_artifacts/<feature>/spec.md`
4. `sdd_artifacts/<feature>/plan.md`
5. `sdd_artifacts/<feature>/research.md`
6. `sdd_artifacts/<feature>/data-model.md` if present
7. all files in `sdd_artifacts/<feature>/contracts/`
8. `sdd_artifacts/<feature>/test-plan.md`
9. `sdd_artifacts/<feature>/quickstart.md`

Stop if spec, plan or test plan is missing. Do not generate generic database/auth/frontend tasks without requirement support.

## Task design rules

- Use stable task IDs `T001`, `T002`...
- Every task must state purpose, exact files to create/change, linked FR/AC IDs, dependencies, test evidence and completion condition.
- Keep tasks small enough to review and execute independently.
- Every behavior-changing implementation task MUST have preceding test-writing task(s). Add explicit RED and GREEN verification steps/task IDs or require the `sdd-tdd` skill for the implementation task.
- Test tasks must be listed before the production implementation task for that behavior.
- Unit tests must use fixtures/mocks; live API tests are separate opt-in tasks.
- Do not mark [P] unless files and dependencies are genuinely independent.
- Do not exceed 50 tasks without explaining why the feature should be split.

## Required task phases for this project

Adapt only when the approved plan requires it:

1. Setup and test harness.
2. Source article contract and fixtures.
3. Zendesk client: pagination, locale and errors.
4. HTML cleaning and Markdown normalization.
5. Stable identity, canonical content and hashing.
6. Chunking/metadata policy (if app-managed) and provider adapter.
7. Upload/index status and citation mapping.
8. Assistant prompt/query/fallback behavior (if included in feature).
9. Incremental sync orchestration, partial failure and restart safety.
10. Docker one-shot runtime and state persistence.
11. Scheduled deployment and log artifact.
12. Regression, tests, README and submission screenshot.

## `tasks.md` required format

For each phase include purpose and exit criteria. Each task:

```markdown
- [ ] T001 [P?] [FR-001/AC-001] Write tests for <behavior> in `tests/...`; expected RED: <behavior missing>; command: `python -m pytest ...`.
- [ ] T002 [FR-001/AC-001] Implement <minimal behavior> in `src/...`; execute via `$sdd-tdd T002`; depends on T001.
- [ ] T003 [FR-001/AC-001] Run regression/lint checks; command: `...`; completion: ...
```

Also include:
- requirement coverage matrix: FR/AC → task IDs;
- dependency graph / execution order;
- MVP path vs optional extra-credit tasks;
- external-service approval gates;
- definition of done.

## Output

Create `sdd_artifacts/<feature>/tasks.md`. Do not write code or change spec/plan. At completion, validate every task path exists in the planned tree or is explicitly a future file, all behavior tasks have earlier tests, all FR/AC are covered, all tasks have exact verification commands, and dependencies are acyclic.

Recommend `$sdd-implement <feature>` or `$sdd-tdd <task-id>` as the next step. Stop.
