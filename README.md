# Content Pipeline Lab

Status: **Scaffolded — BA discovery not yet completed.**

A Python-based take-home project to ingest public OptiSigns Help Center articles, normalize them to Markdown, programmatically load a selected AI knowledge store, and synchronize new/updated articles through a daily one-shot job. This is not a clone of the OptiSigns portal.

## Source documents

- Assignment: `docs/assignment/`
- Business discovery: `docs/business/`
- External technical references: `docs/references/`
- Approved project knowledge: `kb/`
- KB change history after initialization: `kb/CHANGELOG.md`
- Feature specifications and plans: `sdd_artifacts/<feature>/spec.md` and `sdd_artifacts/<feature>/plan.md`
- Feature verification evidence and reports: `sdd_artifacts/<feature>/reports/`

## Workflow

`BA discovery → KB approval → SDD specify → SDD plan → SDD tasks → TDD implementation → test review → analyze/converge`.

## Current status

No implementation code, dependencies, AI provider, scheduler or production configuration has been approved or installed yet. See `docs/STACK-RECOMMENDATION.md` for proposed options.
