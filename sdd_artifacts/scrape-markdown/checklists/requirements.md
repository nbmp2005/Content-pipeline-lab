# Scrape & Markdown requirements checklist

**Status:** Specification and ASM-001 approved by the project owner.
**Evidence:** [Approved specification](../spec.md), [feature intent](../.intent), [assignment §1](../../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=2), and approved BA and KB references below.

## Source and traceability

- [x] REQ-02 is tied to assignment §1, and full-corpus and limit behavior are tied to the [approved ingestion direction](../../../docs/business/scope-and-requirements.md#approved-ingestion-direction). The [requirements table](../spec.md#requirements-and-traceability) maps every requirement to source and acceptance IDs.

## Completeness

- [x] FR-001–006 cover cursor retrieval, a configurable limit, metadata, Markdown conversion, saved files and failure reporting. SC-001 covers the assignment submission minimum.

## Clarity and testability

- [x] US-01–03 each have an independent P1 acceptance check. AC-001–007 specify observable inputs, actions and outcomes in [the acceptance table](../spec.md#acceptance-criteria).

## Scope

- [x] The [scope](../spec.md#outcome-and-scope) keeps ingestion and normalization together and defers provider work, assistant configuration, sync, persistent state and deployment.

## Edge cases

- [x] AC-001–006 cover duplicate identities, capped and invalid inputs, optional and required metadata, broken pagination, conversion and write failures, and a transient source problem.

## Measurable success

- [x] [Success criteria](../spec.md#success-criteria) require 30 distinct successful Markdown outputs for submission and offline evidence for the key behaviors.

## Exact prompt preservation

- [x] The [scope](../spec.md#outcome-and-scope) links the original [prescribed prompt block](../../../docs/business/scope-and-requirements.md#prescribed-system-prompt) as the later assistant's requirement.

## KB alignment

- [x] The spec traces to [source and normalization contracts](../../../kb/contracts/README.md), keeps untrusted HTML outside pipeline control, and requires offline TDD per the [constitution](../../../kb/CONSTITUTION.md).
- [x] The [planning questions and cap assumption](../spec.md#assumptions-dependencies-and-risks) are visible for review. The parser, filename scheme, and retry parameters remain open.
