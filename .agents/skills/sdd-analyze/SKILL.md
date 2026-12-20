---
name: sdd-analyze
description: "Run a read-only evidence-based consistency audit across OptiBot assignment, BA evidence, KB, spec, plan, tasks, contracts, tests, code, runtime logs and deployment artifacts."
---

# SDD Analyze

## Inputs

Argument: feature name, or empty to inspect all feature folders. Read:

1. `AGENTS.md`
2. `docs/assignment/take-home-requirements.md`
3. relevant `docs/business/` source/observation/scope documents
4. `kb/INDEX.md`, constitution, architecture, modules, relevant module/flow/contract/ADR/glossary files
5. `sdd_artifacts/<feature>/spec.md`, checklist, `plan.md`, `research.md`, `data-model.md`, `contracts/`, `test-plan.md`, `quickstart.md`, `tasks.md`
6. `sdd_artifacts/<feature>/reports/tdd-evidence.md`, `sdd_artifacts/<feature>/reports/test-review.md`, and `sdd_artifacts/<feature>/reports/implementation-notes.md` if present
7. relevant `src/`, `tests/`, README, Dockerfile, deployment config and available logs/artifacts

This skill is read-only except for the report it creates. Do not fix findings.

## Analysis checks

### A. Assignment/business traceability
- Is each mandatory assignment item represented in spec/plan/tasks?
- Are requirements based on `DOCUMENTED`/`OBSERVED` evidence or explicit decisions?
- Have `INFERRED`/`UNKNOWN` items been improperly treated as requirements?
- Has full OptiBot functionality leaked into mini-clone scope?

### B. Spec ↔ Plan
- Every FR/NFR/AC addressed?
- Any plan component without requirement/constraint backing?
- Risks, assumptions and non-goals preserved?

### C. Plan ↔ Tasks
- Every planned component and failure path covered by tasks?
- Every task has a requirement/AC and exact paths?
- Dependencies acyclic and tasks realistically scoped?
- Behavior-changing implementation tasks have prior test tasks?

### D. Tasks/TDD ↔ Tests ↔ Code
- Are `[X]` tasks backed by real source files and verification evidence?
- Are RED/GREEN/refactor runs recorded truthfully?
- Do tests validate behavior and failure paths?
- Are there unrequested code paths or tasks with no implementation?

### E. Contracts/data lifecycle ↔ Code
- Do types, required fields, identifiers and error semantics match?
- Is source identity stable across locale/article ID?
- Is canonical content hashed deterministically?
- Is state committed only after successful remote/indexing steps?
- Are old provider documents replaced/deleted according to plan?
- Are restart and partial-failure cases safe?

### F. Ingestion quality
- Does retrieval use public Help Center sources?
- Are headings/links/code/lists preserved?
- Is article URL and metadata retained?
- Are pagination/rate limits/errors handled?

### G. AI/RAG behavior
- Is the mandatory system prompt verbatim?
- Is upload performed through API?
- Are citations mapped to source URLs?
- Are unsupported questions handled without hallucinating?
- Are application chunk counts distinguished from provider-reported counts?

### H. Deployment/observability/security
- Does Docker run once and exit correctly?
- Is scheduled job configured as required?
- Does sync state persist across executions?
- Are added/updated/skipped/failed counts and logs available?
- Are secrets absent from tracked files/logs?

### I. KB/ADR/architecture consistency
- Do modules, flows, contracts, architecture and source code agree?
- Are proposed vs accepted decisions labeled accurately?
- Are cross-references valid and glossary terms consistent?

## Finding format and severity

Every finding requires ID, category, severity, exact location, related FR/AC/task, evidence, impact and recommendation.

- `CRITICAL`: mandatory assignment requirement broken, secret exposure, destructive/unsafe state corruption, or P1 story unusable.
- `HIGH`: core requirement missing or unreliable.
- `MEDIUM`: partial behavior, weak recovery, missing important tests/docs.
- `LOW`: minor clarity/maintainability issue.

Do not report unverified suspicions as findings; put them under questions/limitations.

## Output

For each inspected feature, create `sdd_artifacts/<feature>/reports/` if needed and write `sdd_artifacts/<feature>/reports/analysis-report.md` with scope, date, overall status, findings, severity counts, requirement coverage summary, TDD/test evidence, deployment readiness, constitution compliance and prioritized actions.

Do not edit source, tests, spec, plan or tasks. Report if any artifact could not be inspected.
