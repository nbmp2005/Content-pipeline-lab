# Skill Inventory — v2

## Adapted original skills

| Skill | Primary responsibility | Key outputs |
|---|---|---|
| `kb-init` | Build the OptiBot-specific approved KB | `kb/INDEX.md`, constitution, architecture, modules, flows, contracts, glossary |
| `kb-update` | Change KB with cross-reference integrity | Updated KB and change report |
| `kb-explain` | Explain actual KB content | Explanation with source paths, diagrams, gaps |
| `sdd-on` | Orchestrate an approved feature workflow | Workflow proposal and `.intent` |
| `sdd-specify` | Write testable, traceable requirements | `spec.md`, requirements checklist |
| `sdd-plan` | Research technical choices and design | `plan.md`, `research.md`, `data-model.md`, contracts, test plan, quickstart |
| `sdd-tasks` | Create dependency-ordered executable tasks | `tasks.md` with tests before implementation |
| `sdd-implement` | Execute approved tasks | Code, tests, task progress, lesson record |
| `sdd-analyze` | Read-only consistency audit | `analysis-report.md` |
| `sdd-converge` | Identify gaps and append remediation tasks | `convergence-report.md`, appended tasks |
| `sdd-status` | Show project lifecycle status | Read-only status dashboard |

## New skills

| Skill | Primary responsibility | Key outputs |
|---|---|---|
| `ba-discovery` | Sourced product/business discovery | `docs/business/*.md` |
| `sdd-tdd` | Strict Red-Green-Refactor for one task | TDD evidence record and code/tests |
| `sdd-test-review` | Independent test-quality review | `reviews/test-review-<feature>.md` |

## Design principle

The skills are deliberately specialized. The BA prompt is a reusable brief; `ba-discovery` is the executable workflow that reads that brief. The bootstrap prompt creates folders/placeholders only; it does not execute discovery or implement features.
