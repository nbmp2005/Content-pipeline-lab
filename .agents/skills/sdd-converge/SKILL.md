---
name: sdd-converge
description: "Compare an implemented OptiBot feature against approved requirements and verification evidence, classify concrete gaps, and append remediation tasks without modifying code."
---

# SDD Converge

## Required inputs

Read `AGENTS.md`, the latest `sdd_artifacts/<feature>/analysis-report.md` if present, then `spec.md`, `plan.md`, `tasks.md`, `research.md`, contracts, test plan, TDD evidence, relevant KB modules/flows, and affected `src/`/`tests/` files.

If no feature can be identified, list existing feature directories and ask the user to select one. Do not choose arbitrarily.

## Gap classifications

- `missing`: required behavior has no implementation/test/evidence.
- `partial`: some behavior exists but does not meet all AC.
- `contradicts`: code/test/state conflicts with spec, contract or accepted ADR.
- `unrequested`: code exists without requirement/task backing; flag for decision, not automatic deletion.
- `unverified`: claimed complete but required evidence is absent; do not mislabel as passed.

Severity: CRITICAL (mandatory/P1 or constitution breach), HIGH (core requirement), MEDIUM (partial/reliability/test gap), LOW (minor/documentation).

## Evidence rules

Every gap must cite both sides: the exact requirement/AC/contract and exact source/test/log location. No evidence means record an open question, not a confirmed gap.

## Outputs

1. Append a new numbered `## Phase N: Convergence` section to the end of `sdd_artifacts/<feature>/tasks.md`. Do not edit existing tasks or checkboxes. Include task IDs `CV001...`, severity, classification, requirement ID, exact files, proposed test-first remediation and verification command.
2. Create `sdd_artifacts/<feature>/convergence-report.md` with date, status (`CONVERGED`/`PARTIAL`/`DIVERGED`), gap matrix, detailed findings, evidence references, constitution compliance and recommended order.

Do not implement fixes or change existing code/spec/contracts. Do not delete unrequested code. Stop after writing the report and appended tasks.
