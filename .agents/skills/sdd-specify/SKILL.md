---
name: sdd-specify
description: "Create or revise a testable, evidence-traceable OptiBot feature specification from reviewed BA discovery and approved KB. Defines behavior and acceptance criteria, not implementation details."
---

# SDD Specify

## Required inputs

Read in order:

1. `AGENTS.md`
2. `kb/INDEX.md`, `kb/CONSTITUTION.md`, `kb/ARCHITECTURE.md`, `kb/MODULES.md`
3. relevant `kb/modules/*.md`, `kb/flows/*.md`, `kb/contracts/*.md`, `kb/GLOSSARY.md`, relevant ADRs
4. `docs/assignment/take-home-requirements.md`
5. `docs/business/bot-discovery.md`, `test-matrix.md`, `scope-boundary.md`, `open-questions.md`, and relevant evidence records
6. `agent_learn/INDEX.md` if present

If the KB or reviewed discovery is missing, stop and explain the missing prerequisite. Do not invent business behavior.

## Feature directory and overwrite guard

Choose a 2–4 word kebab-case feature name. Check `sdd_artifacts/<feature>/`. If a spec exists, do not overwrite it. Compare and report whether the request is an amendment to the existing feature or a new feature; obtain explicit direction before replacing approved content.

## Specification rules

- Describe externally observable outcomes; implementation technology belongs in `plan.md`.
- Trace every FR/NFR/AC/SC to exact assignment page/section, `OBS-ID`, `BOT-ID`, KB decision or user decision.
- Use stable identifiers: `US-XX`, `FR-XXX`, `NFR-XXX`, `AC-XXX`, `SC-XXX`, `RISK-XXX`, `ASM-XXX`.
- Distinguish mandatory (`MUST`), recommended (`SHOULD`) and optional (`COULD`).
- Do not claim the mini-clone has full OptiBot account actions.
- Preserve the assignment's prescribed system prompt verbatim in a requirements section or linked source; do not alter it.
- Include measurable acceptance criteria, not subjective words such as "good" or "accurate" without a test method.
- If details are unknown, label assumption/unknown; ask only when the uncertainty blocks a material requirement.

## Required output

Create `sdd_artifacts/<feature>/spec.md` with:

1. metadata (feature, status, date, input sources, owner)
2. problem statement and business outcome
3. actors and system triggers
4. scope and explicit non-goals
5. user/system scenarios, prioritized P1/P2/P3, with independent test
6. functional requirements (stable FR IDs)
7. non-functional requirements (reliability, security, maintainability, observability, timebox/cost where applicable)
8. acceptance criteria in Given/When/Then form (AC IDs)
9. edge cases and failure behavior
10. conceptual entities/data (not physical DB schema)
11. assumptions and open questions
12. traceability matrix linking each FR/AC to evidence and source
13. dependencies and risks

Also create `sdd_artifacts/<feature>/checklists/requirements.md` with sections: source/traceability, completeness, clarity/testability, scope, edge cases, measurable success, exact prompt preservation, KB alignment. Each checkbox must be evaluated; don't tick an item without evidence.

## Validation gate

Check every FR can be tested; every P1 story has an independent test; every requirement has a source; all mandatory assignment requirements are present; all excluded real-product capabilities remain excluded; unknowns are visible. If critical scope or business behavior is unresolved, stop at Draft and list the exact clarification needed.

## Completion report

Report exact file paths, feature name, story/FR/AC counts, checklist pass/fail, unresolved blockers and recommend `$sdd-plan <feature>`. Do not start planning or coding automatically.
