---
name: sdd-plan
description: "Produce a researched technical implementation plan, architecture mapping, data model, contracts, test strategy and quickstart for an approved OptiBot specification. Use after sdd-specify."
---

# SDD Plan

## Required inputs

Read:

1. `AGENTS.md`
2. `kb/INDEX.md`, `CONSTITUTION.md`, `ARCHITECTURE.md`, `MODULES.md`, relevant `modules/`, `flows/`, `contracts/`, `GLOSSARY.md`, ADRs, `CONTRIBUTING.md`
3. `docs/assignment/take-home-requirements.md`
4. relevant reviewed `docs/business/` evidence and `docs/STACK-RECOMMENDATION.md`
5. `sdd_artifacts/<feature>/.intent`
6. `sdd_artifacts/<feature>/spec.md` and `checklists/requirements.md`
7. `agent_learn/INDEX.md` if present

Stop if `spec.md` is missing or has unresolved blockers that materially affect the architecture. Do not make technology decisions unsupported by current official docs or user approval.

## Research protocol

For each technology/API choice:
- prefer official docs and current SDK reference;
- record access date and version/API surface;
- verify lifecycle operations needed by the assignment (upload, list, update, delete, index-status, retrieval and citations as applicable);
- verify quota/pricing/retention caveats where relevant;
- compare realistic alternatives and implementation effort;
- mark decision `PROPOSED` unless user approves it or an accepted ADR exists.

Do not use deprecated Assistants API patterns. If OpenAI is selected, plan for the current Responses API + File Search surface. If Gemini is selected, verify the current File Search/SDK API surface. Do not create a multi-provider architecture unless needed.

## Required outputs

Create the following under `sdd_artifacts/<feature>/`:

### `plan.md`
Sections: summary; scope; technical context; architecture decision; component/module mapping; data flow; trust boundaries; source layout; runtime/deployment model; observability; security/secrets; failure/recovery; migration/state persistence; constitution check; alternatives; complexity tracking; risks; implementation sequence.

### `research.md`
For each decision D1...: question; options; chosen/proposed; official evidence URLs; SDK/API version; lifecycle behaviors verified; rationale; alternatives rejected; costs/risks; unresolved assumptions; status (`PROPOSED`/`ACCEPTED`).

### `data-model.md`
Conceptual entities and fields: source article, normalized document, optional chunk, provider document/file, sync manifest entry, run report. Include identity, lifecycle, relations, invariants, retention and state transitions. Avoid adding a database if the design does not require one.

### `contracts/`
Create only contracts relevant to this feature. Each contract includes purpose, schema/fields/types, required vs optional, invariants, error semantics, example payload, owner module and versioning. At minimum consider source article, normalized document, provider adapter, sync state and run report when relevant.

### `test-plan.md`
Map each FR/AC to unit, mocked integration, provider smoke and end-to-end tests. Define fixtures, mocks, deterministic clock, temporary state, test commands and what must not run in normal CI. Include test-first order.

### `quickstart.md`
Prerequisites; environment setup; local run; offline tests; explicit opt-in live smoke test; Docker one-shot run; scheduled job configuration placeholders; state persistence; log inspection; troubleshooting. Do not include real secrets.

### `checklists/plan.md`
Architecture/requirement traceability, API lifecycle verified, state persistence, TDD, security, deployment, costs/timebox and failure handling checklist.

## OptiBot-specific design questions to resolve

- Source article identity: article ID + locale; canonical URL is metadata, not sole identity.
- Article list pagination and incremental endpoint availability.
- HTML-to-Markdown fidelity and deterministic canonicalization before hashing.
- Provider file/document lifecycle for replacement and deletion.
- Indexing state and safe retry semantics.
- Metadata/citation preservation from each retrieved chunk/document back to `Article URL:`.
- Application chunking vs provider-managed chunking; avoid accidental double chunking.
- Partial failure and state commit ordering.
- Persistent state across daily scheduled container runs.
- Honest logging of local chunk counts vs provider-reported counts.

Do not settle any of these by guessing. Research or mark as unresolved.

## Quality gate

Every design element maps to FR/AC or an explicit cross-cutting constraint. Every external API behavior is supported by a current official reference. Every proposed technology decision is labeled. Test plan covers happy path, boundaries and failure/recovery. No unrequired frontend/database/auth services are introduced.

## Completion report

List all outputs and decisions, cite official reference URLs, flag open decisions and explain whether the plan is ready for `$sdd-tasks <feature>`. Do not create tasks automatically.
