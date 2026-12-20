# OptiBot mini-clone knowledge base

**Status:** Initialized from approved BA discovery. KB review pending.
**Last updated:** 2026-12-20 (project workspace date).

OptiBot is a guidance-only support assistant backed by public OptiSigns articles. The project delivers a Python article pipeline, API-based knowledge-store upload, a provider-hosted assistant and a daily one-shot sync job.

## Sources and precedence

1. [Original assignment PDF](../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf) controls scope, deliverables and grading. [Requirements and approved direction](../docs/business/scope-and-requirements.md) is the current extraction and scope record.
2. [Source analysis](../docs/business/source-analysis.md), [source registry](../docs/references/source-registry.md), [warm-up observations](../docs/business/optibot-observations.md), and [evaluation](../docs/business/chatbot-evaluation.md) supply discovery evidence. All six mini-clone evaluation cases remain **NOT RUN**.
3. [Repository instructions](../AGENTS.md) govern engineering and approval. This KB records the resulting project rules and proposed design. Reviewed feature artifacts refine the KB and tests record implementation evidence.
4. [Technical recommendations](../docs/STACK-RECOMMENDATION.md) supply candidates for later validation.

Use assignment and approved project decisions as requirements. Keep official documentation, observations, inferences and unknowns distinct. The OptiSigns warm-up is complete and AI-platform account setup is unverified. The mandatory provider-UI screenshot remains pending.

## Reading order and indexes

| Read | Purpose |
| --- | --- |
| [Constitution](CONSTITUTION.md) | Scope and engineering rules |
| [Architecture](ARCHITECTURE.md) | System context, data flow and open decisions |
| [Module index](MODULES.md) and [module cards](modules/README.md) | Responsibilities and interfaces |
| [Contract index](contracts/README.md) | Provider-neutral data and operation boundaries |
| [Flow index](flows/README.md) | Initial load, support query, daily sync and recovery |
| [Glossary](GLOSSARY.md) and [contributing](CONTRIBUTING.md) | Shared terminology and verification |
| [Decision index](ADR/README.md) and [patterns](patterns/README.md) | Confirmed direction and candidate design choices |
| [Changelog](CHANGELOG.md) | Project-wide KB change history |
