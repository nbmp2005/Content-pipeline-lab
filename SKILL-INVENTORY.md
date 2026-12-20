# Skill Inventory — v2

## Adapted original skills

| Skill | Primary responsibility | Key outputs |
|---|---|---|
| `kb-init` | Build the OptiBot-specific approved KB | `kb/INDEX.md`, `kb/CHANGELOG.md`, constitution, architecture, modules, flows, contracts, glossary |
| `kb-update` | Change KB with cross-reference integrity | Updated KB and appended `kb/CHANGELOG.md` entry |
| `kb-explain` | Explain KB content and change history | Read-only explanation with source paths, decisions, and gaps |
| `sdd-on` | Orchestrate an approved feature workflow | Workflow proposal and `.intent` |
| `sdd-specify` | Write testable, traceable requirements | `spec.md`, requirements checklist |
| `sdd-plan` | Research technical choices and design | `sdd_artifacts/<feature>/plan.md`, `research.md`, `data-model.md`, contracts, test plan, quickstart |
| `sdd-tasks` | Create dependency-ordered executable tasks | `tasks.md` with tests before implementation |
| `sdd-implement` | Execute approved tasks | Code, tests, task progress, lesson record, and `sdd_artifacts/<feature>/reports/implementation-notes.md` when needed |
| `sdd-analyze` | Read-only consistency audit | `sdd_artifacts/<feature>/reports/analysis-report.md` |
| `sdd-converge` | Identify gaps and append remediation tasks | `sdd_artifacts/<feature>/reports/convergence-report.md` and appended tasks |
| `sdd-status` | Show project lifecycle status | Read-only dashboard based on feature artifacts, reports, and KB history |

## New skills

| Skill | Primary responsibility | Key outputs |
|---|---|---|
| `ba-discovery` | Sourced product/business discovery | `docs/business/*.md` |
| `sdd-tdd` | Strict Red-Green-Refactor for one task | `sdd_artifacts/<feature>/reports/tdd-evidence.md` and code/tests |
| `sdd-test-review` | Independent test-quality review | `sdd_artifacts/<feature>/reports/test-review.md` |

## Design principle

The skills are deliberately specialized. The BA prompt is a reusable brief; `ba-discovery` is the executable workflow that reads that brief. The bootstrap prompt creates folders/placeholders only; it does not execute discovery or implement features.
