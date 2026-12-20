---
name: sdd-on
description: "Orchestrate an OptiBot feature from reviewed requirements and approved KB by checking artifacts, mapping requirements to modules and proposing the exact SDD skill sequence. Does not implement code."
---

# SDD Orchestrator

## Input

`$ARGUMENTS` should identify a feature or describe a feature request. If absent, inspect `sdd_artifacts/` and ask which feature to resume only when multiple plausible targets exist.

## Required preflight

Read:

1. `AGENTS.md`
2. `kb/INDEX.md`
3. `kb/CONSTITUTION.md`
4. `kb/ARCHITECTURE.md`
5. `kb/MODULES.md`
6. relevant `kb/modules/*.md`, `kb/flows/*.md`, contracts and ADRs
7. `docs/assignment/take-home-requirements.md`
8. relevant `docs/business/*.md`
9. `agent_learn/INDEX.md` if present

If KB is missing, recommend `$kb-init` and stop. If discovery is incomplete for a requirement that depends on product behavior, flag it rather than filling the gap.

## Artifact scan

Inspect `sdd_artifacts/` and identify:
- existing feature folders with same/similar scope;
- `.intent`, `spec.md`, checklists, `sdd_artifacts/<feature>/plan.md`, `research.md`, contracts, `test-plan.md`, and `tasks.md`;
- evidence and review status from the files in `sdd_artifacts/<feature>/reports/`, when present;
- features partially implemented or waiting for review.

Do not create or overwrite a feature if a similar one exists. Explain resume/update/new-feature options.

## Feature analysis

Extract: feature name (`kebab-case`), objective, actor/system trigger, requirements/AC IDs, involved modules, affected contracts/flows, dependencies, risks, in-scope and non-goals. Ensure feature scope traces to assignment or approved decision.

## Workflow decision

Recommend only the missing next stage:
- no spec → `$sdd-specify <feature>`;
- spec but no plan → `$sdd-plan <feature>`;
- plan but no tasks → `$sdd-tasks <feature>`;
- tasks with pending work → `$sdd-implement <feature>` or `$sdd-tdd <task-id>`;
- implementation done → `$sdd-test-review <feature>` then `$sdd-analyze <feature>`;
- verified gaps → `$sdd-converge <feature>`.

Never skip specification or planning. Never run implementation automatically.

## Outputs

Create/update only `sdd_artifacts/<feature>/.intent` after checking for conflicts. `.intent` must include feature, input description, created date, status, requirement IDs, affected modules, and stage statuses. Do not create a spec/plan/tasks here.

Report a table: stage, current state, skill command, required input, expected output. Include constitution gates and unresolved blockers. Stop after the workflow proposal.
