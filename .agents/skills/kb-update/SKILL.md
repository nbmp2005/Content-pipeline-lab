---
name: kb-update
description: "Update the approved OptiBot KB after a sourced requirement, product observation, contract, module, flow or architecture decision changes. Preserve history and validate every cross-reference."
---

# KB Update

## Inputs to read

1. `AGENTS.md`
2. `kb/INDEX.md` and `kb/CHANGELOG.md` if present
3. `kb/CONSTITUTION.md`
4. `docs/business/open-questions.md` and the relevant evidence record, if the change is evidence-driven
5. The primary affected KB file(s)
6. All cross-referenced module, flow, contract and ADR files
7. Related `sdd_artifacts/<feature>/spec.md`, `plan.md`, `tasks.md` if they already exist

## Step 1 — classify the requested change

Classify as `OBSERVED`, `DOCUMENTED`, `INFERRED`, `USER-DECIDED`, or `CORRECTION`. Identify primary and secondary files.

| Change | Primary files | Cross-reference checks |
|---|---|---|
| New article source/API field | `modules/source-ingestion.md`, `contracts/source-article.md` | architecture, flows, glossary |
| HTML/Markdown behavior | `modules/article-normalization.md`, `contracts/normalized-article.md` | ingestion flow, glossary, tests/spec |
| Provider/chunking/indexing | ADR, `modules/knowledge-indexing.md`, `contracts/provider-adapter.md` | architecture, assistant flow, plan/spec |
| Assistant prompt/citation/fallback | `modules/assistant-query.md` | assignment extraction, test matrix, prompt contract, flows |
| Hash/delta/state behavior | `modules/incremental-sync.md`, `contracts/sync-state.md` | daily sync flow, architecture, data model |
| Scheduler/persistence/logs | `modules/scheduling-observability.md`, `contracts/run-report.md` | architecture, deployment flow, quickstart |
| New glossary term | `GLOSSARY.md` | all affected docs |

## Step 2 — evidence gate

If the change is based on an observation, require a screenshot/transcript or exact user report. If documented, require official source. If inferred, keep the claim labeled and do not update normative rules as fact. If user-decided, record the explicit decision and date.

## Step 3 — apply the smallest consistent update

- Preserve existing headings and stable IDs unless there is a clear reason to revise them.
- Never delete historical decisions. Mark superseded ADRs and link the replacement.
- Create an ADR when changing provider, chunking ownership, sync identity/lifecycle, persistence, scheduler or any material architecture decision.
- Update `kb/INDEX.md` last-updated and links.
- Do not silently rewrite an approved spec. If behavior changes, add an impact note and recommend re-specification/replanning.

## Step 4 — validate

Check all links; module/flow/contract cross-references; glossary terminology; decision status; evidence labels; and impact on existing SDD artifacts. Check there are no dangling references or contradictions.

## Output

Append a structured entry to `kb/CHANGELOG.md` for each completed KB update. Preserve previous entries. If an initialized KB has no changelog yet, add a `# KB Changelog` heading and link the file from `kb/INDEX.md`.

```markdown
## YYYY-MM-DD — Change summary

- Date:
- Change request:
- Evidence classification and source links:
- Changed KB files:
- Decision impact:
- Affected specifications/tasks:
- Validation results:
- Unresolved items:
```

Use exact repo paths, requirement/task IDs where relevant, and actual validation results. Use `None` for an inapplicable field and `NOT RUN` for checks that were skipped. Check the new changelog and index links. Do not modify implementation code.

## Stop conditions

Stop before modifying if evidence is missing, the user has not approved a destructive reinitialization, or the request conflicts with the assignment. Explain the conflict and suggest the smallest resolution.
