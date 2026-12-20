# Repository Bootstrap Prompt — paste into Codex

You are operating inside the root of a **new, dedicated OptiBot take-home repository**. Your task is to create the agreed repository skeleton and initial project-control files. This is a setup task only, not feature implementation.

## Mandatory preflight (read-only)

1. Print the current working directory and inspect the repository root.
2. Run `git status --short --branch` and determine whether this is a newly initialized repository.
3. Read `AGENTS.md`, `README-SETUP.md`, `SKILL-INVENTORY.md`, and the following supplied project references if present:
   - `docs/BA-DISCOVERY-PROMPT.md`
   - `docs/EXPLORATION-QUESTION-BANK.md`
   - `docs/STACK-RECOMMENDATION.md`
   - `docs/business/PUBLIC-SITE-DISCOVERY-2026-12-19.md`
4. Inspect `.agents/skills/` and confirm each skill has its own `<skill-name>/SKILL.md`.
5. Check whether any target directories or files already exist. Do not overwrite user content.

If this repository contains an unrelated existing codebase, existing `kb/`, or existing `sdd_artifacts/`, stop and report the conflict. Do not repurpose it.

## Goal

Create the following directory structure. Keep the supplied skills and their reference files intact; do not rewrite them during bootstrap.

```text
repository-root/
├── .agents/
│   └── skills/                         # supplied; preserve
├── AGENTS.md                           # supplied; review, do not replace
├── README.md                           # create initial project README
├── .gitignore                          # create safe Python/project ignores
├── .env.sample                         # placeholders only; no real secrets
├── docs/
│   ├── assignment/
│   │   └── README.md
│   ├── business/
│   │   └── README.md
│   ├── references/
│   │   └── README.md
│   └── templates/
│       ├── evidence-record-template.md
│       ├── discovery-report-template.md
│       └── test-case-template.md
├── kb/
│   └── README.md                       # explain KB is pending BA discovery
├── sdd_artifacts/
│   └── README.md
├── agent_learn/
│   ├── INDEX.md
│   └── lessons/
│       └── .gitkeep
├── src/
│   └── README.md                       # no application code yet
├── tests/
│   ├── README.md
│   └── fixtures/
│       └── .gitkeep
├── data/
│   ├── articles/
│   │   └── .gitkeep
│   └── chunks/
│       └── .gitkeep
└── state/
    └── .gitkeep
```

The detailed KB files (`INDEX.md`, `CHANGELOG.md`, `CONSTITUTION.md`, `ARCHITECTURE.md`, `MODULES.md`, `GLOSSARY.md`, `CONTRIBUTING.md`, `ADR/`, `contracts/`, `modules/`, `flows/`, `patterns/`) must be created later by `$kb-init` after discovery evidence is reviewed. Do not fabricate their content during bootstrap.

Likewise, do not create a feature folder under `sdd_artifacts/` yet. `$sdd-specify` owns feature artifacts after discovery and KB approval.
Later phases create `sdd_artifacts/<feature>/plan.md` and add verification evidence and reports under `sdd_artifacts/<feature>/reports/` as needed.

## File requirements

### `README.md`
Include:
- project purpose and scope (clearly state that it is not a full OptiSigns clone);
- current status: `Scaffolded — discovery not yet completed`;
- links to assignment, business discovery, KB, and SDD artifacts;
- a short planned workflow: BA discovery → KB → specify → plan → tasks → TDD → review;
- setup commands only when supported by the supplied stack proposal; mark dependencies as not installed yet.

### `.gitignore`
At minimum ignore:
- `.env` and local secret files;
- `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.coverage`, `htmlcov/`, `.ruff_cache/`, `.venv/`, `venv/`;
- local SQLite/database files and transient logs;
- deployment credentials and provider download/cache folders.
Do not blanket-ignore `data/articles/` unless the README explains the decision. Do not ignore source docs needed for review by accident.

### `.env.sample`
Use placeholders only. Include proposed variable names such as `GEMINI_API_KEY`, `AI_PROVIDER`, `ZENDESK_BASE_URL`, `ZENDESK_LOCALE`, and log-level configuration only when consistent with the supplied stack proposal. Add comments that values are examples and no real key belongs here. Do not decide provider-specific final configuration if the provider has not been approved; mark it as proposed.

### README placeholders
Each README must explain the folder's ownership, what belongs there, and which skill creates or updates its contents. Avoid empty files and avoid inventing business facts.

### Templates
Create concise reusable templates:
- Evidence record: ID, type (`OBSERVED`/`DOCUMENTED`/`INFERRED`/`UNKNOWN`), statement, source/URL, date, confidence, follow-up.
- Discovery report: scope, actors, intents, observed behavior, documented behavior, unknowns, out-of-scope, risks.
- Test case: ID, requirement/AC, preconditions, input, action, expected observable result, evidence/source, priority.

## Output and validation

1. Create only missing directories/files. If a file exists, compare it and leave it unchanged unless the user explicitly authorized update.
2. Do not install packages, create application code, call external APIs, create credentials, commit, push, or deploy.
3. Do not copy the take-home PDF unless it is already present in the repository or the user explicitly provided a source path. If missing, leave `docs/assignment/README.md` with an exact instruction for the user to copy it there.
4. Run `git diff --check` if Git is initialized.
5. Print the final tree (maximum depth 4), list created vs preserved files, report any missing user-supplied inputs, and state the exact next action: run `$ba-discovery`.
6. Stop after bootstrap. Do not automatically invoke `$ba-discovery` in the same run.
