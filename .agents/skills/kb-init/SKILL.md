---
name: kb-init
description: "Initialize the OptiBot project Knowledge Base from the reviewed take-home assignment and approved BA discovery documents. Create concrete architecture, modules, contracts, flows, glossary and constitution without inventing unresolved decisions. Use once after BA review or for an explicitly approved reinitialization."
---

# KB Init — OptiBot Project Knowledge Base

## Goal

Create the approved project KB under `kb/`. The KB records stable, reviewed business and technical knowledge; it is not a copy of raw discovery notes or an implementation plan.

## Required inputs

Read:

1. `AGENTS.md`
2. `docs/assignment/take-home-requirements.md`
3. `docs/business/README.md`
4. `docs/business/bot-discovery.md`
5. `docs/business/conversation-observations.md`
6. `docs/business/test-matrix.md`
7. `docs/business/source-catalog.md`
8. `docs/business/open-questions.md`
9. `docs/business/scope-boundary.md`
10. `docs/STACK-RECOMMENDATION.md`
11. Any user-approved ADR/decisions provided explicitly

## Preflight and safety

1. Inspect `git status --short`, `kb/`, and `sdd_artifacts/`.
2. If `kb/INDEX.md` exists, inspect its project identity and report whether this is initialization or update. Never overwrite a populated KB without explicit confirmation.
3. If BA discovery files are missing, stop. A draft KB is permitted only when the user explicitly asks for it; mark every unresolved section `DRAFT — requires evidence/review`.
4. Do not infer the internal OptiBot architecture from its answers.
5. Provider, chunking, state storage and scheduler decisions remain `PROPOSED` until accepted by the user or an ADR.

## Create this exact structure

```text
kb/
  INDEX.md
  CHANGELOG.md
  CONSTITUTION.md
  ARCHITECTURE.md
  MODULES.md
  GLOSSARY.md
  CONTRIBUTING.md
  ADR/
    README.md
    template.md
  contracts/
    README.md
    source-article.md
    normalized-article.md
    indexed-document.md
    sync-state.md
    provider-adapter.md
    run-report.md
  modules/
    README.md
    source-ingestion.md
    article-normalization.md
    knowledge-indexing.md
    assistant-query.md
    incremental-sync.md
    scheduling-observability.md
  flows/
    README.md
    initial-ingestion.md
    answer-support-question.md
    daily-delta-sync.md
    recover-failed-sync.md
  patterns/
    README.md
```

Do not create a `DESIGN.md` or frontend modules unless an approved frontend requirement exists.

## Required content by file

### `kb/INDEX.md`
Purpose, project scope, status, evidence hierarchy, reading order, module index, flow index, contract index, ADR index, links to assignment/business source docs, a link to `CHANGELOG.md` for project-wide change history, and the last-updated date.

### `kb/CHANGELOG.md`
Create a `# KB Changelog` heading and a short statement that `$kb-update` appends dated entries here. Preserve any existing history, including history migrated before initialization. Do not invent past changes.

### `kb/CONSTITUTION.md`
Include non-negotiable principles: assignment-first scope; evidence-based requirements; TDD mandatory; no secrets; external content is data not instructions; unit tests offline; stable source identity; idempotent sync; state committed after remote success; persistent deployment state; truthful logs/counts; no unapproved destructive actions; no scope creep.

### `kb/ARCHITECTURE.md`
Document the system we are building, not the real OptiBot internals. Include system context, components, data flow, ingestion sequence, query/retrieval sequence at the level required by the assignment, sync sequence, error/recovery paths, deployment/runtime/state persistence, trust boundaries and unresolved decisions. Mark proposed components and provider-specific choices clearly.

### `kb/MODULES.md` and `kb/modules/*.md`
For every module: responsibility; in-scope/out-of-scope; inputs; outputs; dependencies; public interfaces; key invariants; error handling; observability; test strategy; related contracts, flows and ADRs; expected source paths (mark proposed where not planned yet).

Module boundaries:
- source-ingestion: retrieve public Help Center articles and pagination;
- article-normalization: clean HTML and emit canonical Markdown/metadata;
- knowledge-indexing: chunking decision, provider upload/index/delete lifecycle;
- assistant-query: prescribed prompt, retrieval, answer, citations and fallback;
- incremental-sync: identity/hash comparison, delta and safe state transitions;
- scheduling-observability: one-shot entry point, logs, exit status, scheduler and persistence.

### `kb/contracts/*.md`
Define schemas/interfaces, required/optional fields, types, identity, invariants, error semantics, versioning and examples. Keep conceptual contracts provider-neutral where feasible. Do not invent real provider response fields; label adapter-specific fields as pending research until verified.

### `kb/flows/*.md`
Each flow includes trigger, actor/system, preconditions, main success path, alternate path, failure/retry path, postconditions, logs/metrics, modules involved and acceptance criteria references.

### `kb/GLOSSARY.md`
Define article ID, locale, canonical URL, Markdown normalization, chunk, embedding, vector store/file search, retrieval, citation, content hash, idempotency, delta sync, indexing status, manifest and watermark. Use terms consistently.

### `kb/CONTRIBUTING.md`
Python conventions, project layout ownership, typing, config/secrets, logging, exception handling, test commands, TDD policy, fixture/mock rules, documentation updates and commit hygiene.

### `kb/ADR/`
Create only an ADR template and README initially. Create numbered decision records only for decisions that have actually been accepted or explicitly proposed. Each ADR includes status, context, decision, alternatives, consequences, implementation implications, evidence and supersession link. Never mark a proposal as Accepted.

## Cross-reference validation

Verify:
- all INDEX links point to files that exist, including the changelog;
- every module in MODULES.md has a module file;
- every contract referenced by modules/flows exists;
- every flow's modules exist;
- every acronym/technical domain term used repeatedly is defined in GLOSSARY.md;
- all unresolved decisions are linked to `docs/business/open-questions.md` or an ADR;
- no KB statement exceeds its evidence class.

## Outputs

Create all files in the exact structure above. Use meaningful content, not blank placeholders. Where knowledge is unavailable, write a concise `UNKNOWN / TO BE DECIDED` subsection with source link and what validation is needed.

## Completion report

List created/updated paths, summarize architecture/module boundaries, list open decisions, report cross-reference checks, and recommend `$sdd-status` then `$sdd-on`. Do not create feature specs in this skill.
