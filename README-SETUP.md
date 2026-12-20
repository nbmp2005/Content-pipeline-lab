# OptiBot SDD/TDD Kit v2

This package provides a Codex-oriented repository workflow for the OptiBot Mini-Clone take-home. It contains detailed skills, project-wide instructions, discovery prompts, evidence templates, and a bootstrap prompt. It does **not** contain a completed scraper, assistant, vector store, or deployment.

## 1. Use a separate repository

Create a new repository dedicated to the take-home. Do not use an unrelated Graduation/BugReproduction repository: its `.git`, `kb/`, `sdd_artifacts/` and `agent_learn/` belong to another project.

```powershell
mkdir content-pipeline-lab
cd content-pipeline-lab
git init
```

Extract this ZIP into the repository root. Preserve the `.agents` hidden directory.

## 2. Skill layout

Every skill is a separate folder:

```text
.agents/skills/<skill-name>/SKILL.md
```

Each `SKILL.md` has YAML frontmatter with `name` and a specific `description`, followed by trigger conditions, exact input paths, ordered execution steps, expected output paths, quality gates, stop conditions and a completion report. Skills may use supporting templates under their own `references/` folder or under `docs/templates/`.

Start a new Codex session after extracting or changing skills if they are not immediately detected. Use `/skills` to inspect available skills, then invoke a skill explicitly with `$skill-name`.

Official references: [Agent Skills](https://developers.openai.com/api/docs/guides/tools-skills) and [Codex workflow example](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex).

## 3. Two separate actions: bootstrap and discovery

**First:** use `BOOTSTRAP-PROMPT.md` once to create the agreed repo skeleton and placeholder READMEs. This does not create business decisions, KB content, feature specs, application code or dependencies.

**Second:** invoke `$ba-discovery`. The `ba-discovery` skill is the actual workflow. It reads `docs/BA-DISCOVERY-PROMPT.md` as its detailed mission/context and `docs/EXPLORATION-QUESTION-BANK.md` as the question inventory. Do not run the standalone prompt as an additional discovery workflow; that would duplicate work.

You must manually test the logged-in OptiBot and provide screenshots/transcripts. The agent can research public Help Center pages, but cannot infer private portal conversation behavior from the public site.

## 4. Recommended lifecycle

1. Bootstrap repository using `BOOTSTRAP-PROMPT.md`.
2. Copy the original take-home PDF into `docs/assignment/`.
3. Run `$ba-discovery`; manually collect and provide OptiBot observations.
4. Review `docs/business/` outputs.
5. Run `$kb-init`; review and approve the KB.
6. Run `$sdd-status` and `$sdd-on`.
7. Run `$sdd-specify <feature>` → `$sdd-plan <feature>` → `$sdd-tasks <feature>`.
8. Run `$sdd-implement <feature>` or `$sdd-tdd <task-id>`.
9. Run `$sdd-test-review <feature>` → `$sdd-analyze <feature>` → `$sdd-converge <feature>` as needed.

Do not skip human review gates. Do not ask the agent to implement during discovery or planning.

Feature plans live at `sdd_artifacts/<feature>/plan.md`. The feature's `reports/` directory holds TDD evidence and review reports. `$kb-init` creates `kb/CHANGELOG.md` for project-wide history, and `$kb-update` appends entries there.

## 5. Scope reminder

The take-home requires an article-ingestion and knowledge-grounded support assistant pipeline, programmatic AI-provider upload, daily delta synchronization, Docker execution, job logs, README and screenshot. The wider OptiBot product may expose actions beyond the take-home. Those wider actions are discovery context, not implementation requirements.
