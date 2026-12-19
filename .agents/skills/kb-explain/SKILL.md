---
name: kb-explain
description: "Explain the actual OptiBot project KB, a module/contract/flow/ADR, the end-to-end ingestion or RAG query lifecycle, or the daily synchronization design using cross-referenced source files."
---

# KB Explain

## Required reading order

Always read `kb/INDEX.md` first, then `kb/CONSTITUTION.md`. If either is missing, explain that the KB is not initialized and recommend `$kb-init`; do not invent an architecture.

## Query routing

| User asks | Read these exact paths |
|---|---|
| overview | `kb/INDEX.md`, `kb/ARCHITECTURE.md`, `kb/MODULES.md` |
| architecture | `kb/ARCHITECTURE.md`, relevant `kb/ADR/*.md`, `kb/modules/*.md` |
| module X | `kb/MODULES.md`, `kb/modules/X.md`, related contracts, flows and ADRs |
| flow X | `kb/flows/README.md`, `kb/flows/X.md`, all referenced modules/contracts |
| contracts | `kb/contracts/README.md` and relevant contract files |
| decisions | `kb/ADR/README.md` and relevant ADRs, including superseded status |
| pipeline | `kb/flows/initial-ingestion.md`, `kb/modules/source-ingestion.md`, `article-normalization.md`, `knowledge-indexing.md`, referenced contracts |
| assistant/RAG | `kb/flows/answer-support-question.md`, `kb/modules/assistant-query.md`, `knowledge-indexing.md`, prompt/provider contracts |
| sync | `kb/flows/daily-delta-sync.md`, `recover-failed-sync.md`, `kb/modules/incremental-sync.md`, `scheduling-observability.md`, sync/run-report contracts |
| testing | `kb/CONSTITUTION.md`, `kb/CONTRIBUTING.md`, relevant feature `test-plan.md` and `tasks.md` |
| glossary term | `kb/GLOSSARY.md` plus documents using the term |

## Execution

1. Resolve the requested topic to exact file paths.
2. Read each relevant file fully enough to understand its context.
3. Follow links/cross-references rather than summarizing one isolated file when the question is about interactions.
4. Separate what the KB states from your explanation or inference.
5. Identify conflicts, stale decisions, missing files and `UNKNOWN` items.

## Output format

```markdown
# KB Explanation: <topic>

## Sources read
- `path` — why it is relevant

## Explanation
<plain-language explanation>

## End-to-end flow (if relevant)
<ordered steps or Mermaid diagram>

## Contracts and invariants
<important inputs, outputs and rules>

## Related decisions
<ADR IDs and status>

## Gaps / contradictions
<evidence-based list or None found>

## What the KB cannot currently answer
<unknowns>
```

Never claim a provider API works in a particular way unless the approved KB/official reference supports it. Never modify files in this skill.
