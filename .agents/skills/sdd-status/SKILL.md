---
name: sdd-status
description: "Produce a read-only dashboard of OptiBot repository setup, BA discovery, KB health, feature artifacts, task progress, TDD evidence, tests, Docker, scheduled deployment and open blockers."
---

# SDD Status

## Behavior

Read-only. Do not modify files, rerun tests, contact external APIs or infer success from filenames. Inspect current repository paths and latest recorded evidence.

## Checks

### Repository/bootstrap
- Is `AGENTS.md` present?
- Are the expected directories present?
- Is the original take-home PDF and extraction present?
- Are skills present under `.agents/skills/<name>/SKILL.md`?

### Business discovery
- Are the six required `docs/business/` reports present?
- Is the source catalog populated with official URLs?
- How many tests are `PASS`, `FAIL`, `INCONCLUSIVE`, `NOT RUN`?
- Are authenticated OptiBot observations backed by supplied screenshots/transcripts?
- What unknowns remain?

### KB health
Check `kb/INDEX.md` and its link to `kb/CHANGELOG.md`, plus the constitution, architecture, modules, glossary, contributing, contracts, modules, flows, ADRs and cross-references. Report missing vs empty vs draft vs accepted distinctly.

### SDD feature status
For each `sdd_artifacts/<feature>/`, inspect spec/checklist, `plan.md`, research, model, contracts, test plan, quickstart, and tasks. Read these files under `sdd_artifacts/<feature>/reports/` when present:

- `tdd-evidence.md`
- `test-review.md`
- `analysis-report.md`
- `convergence-report.md`
- `implementation-notes.md` (optional)

Count tasks from actual checkbox states. Distinguish completed, pending, blocked and missing.

### TDD and tests
Only report `PASS` if a recorded command/result exists. Otherwise use `NOT RUN`, `UNKNOWN` or `FAILED`. Never rerun by default.

### Runtime/deployment
Inspect Dockerfile, scheduler config, state persistence design, latest run artifacts/log URLs and screenshot/README deliverables. Do not claim deployed if only config exists.

## Output

Produce a compact dashboard:

1. overall stage;
2. repo/bootstrap health;
3. BA evidence coverage;
4. KB health;
5. feature progress table;
6. TDD/test evidence;
7. deployment/submission readiness;
8. blockers;
9. one exact next skill command with reason.

Do not write a report file unless the user explicitly asks for one.
