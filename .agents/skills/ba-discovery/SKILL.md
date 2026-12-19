---
name: ba-discovery
description: "Run a sourced Business Analyst discovery for the OptiBot mini-clone: analyze the assignment, research public Help Center articles/API, turn human-supplied OptiBot transcripts into evidence, define scope and produce the six business discovery documents. Use before kb-init or when discovery evidence changes."
---

# BA Discovery — OptiBot

## Purpose and boundaries

Execute the discovery workflow described in `docs/BA-DISCOVERY-PROMPT.md`. This skill is the operational procedure; the prompt file is its detailed brief and the question bank is its test inventory. Do not run the brief as a second independent workflow.

Discovery is read-mostly. Do not write application code, select/lock the final stack, initialize the KB, create feature specifications, or make account changes.

## Required input paths

Read in this order:

1. `AGENTS.md`
2. `docs/BA-DISCOVERY-PROMPT.md`
3. `docs/EXPLORATION-QUESTION-BANK.md`
4. `docs/assignment/README.md` and the original PDF in `docs/assignment/`
5. `docs/assignment/take-home-requirements.md` if already present
6. `docs/business/README.md`
7. Existing `docs/business/*.md` reports, if any
8. User-supplied OptiBot screenshots/transcripts and their descriptions

If the original assignment PDF or extracted requirements are missing, do not invent exact requirements. Produce only a clearly marked preliminary discovery report and list the missing input.

## Preflight

1. Inspect repository root and `git status --short`.
2. List existing `docs/business/` files. Never overwrite human observation logs without comparing them.
3. Identify which evidence came from the user, official public pages, assignment PDF or inference.
4. Confirm access to a web research/browser tool. If unavailable, state that public-site research was not performed; do not claim to have crawled the site.

## Execution steps

### Step 1 — Extract the assignment

Read all pages, including page images where tables/visuals may contain requirements. Create `docs/assignment/take-home-requirements.md` with:

- objective and timebox;
- exact mandatory requirements grouped by phase;
- the system prompt copied verbatim;
- exact deliverables;
- grading table and pass/bonus criteria;
- explicit hints/constraints;
- page/section reference for every extracted item;
- ambiguity or text extraction caveats.

Do not paraphrase the mandatory prompt in its verbatim block.

### Step 2 — Research the public Help Center

Open `https://support.optisigns.com/`. Record the current category/section taxonomy and select representative articles across setup, screens, content/apps, playlists, scheduling, Designer/use cases, troubleshooting, accounts/security and FAQs.

Investigate the public Zendesk Help Center API. Verify actual endpoint behavior and response fields from official docs or live public responses. Distinguish the public Help Center API from product/account GraphQL APIs. Record pagination, locale, `id`, `title`, `body`, `html_url`, `updated_at`/`edited_at` fields only when confirmed. Do not claim a full 30-article ingestion was performed during discovery.

### Step 3 — Analyze the chatbot evidence

Use `docs/EXPLORATION-QUESTION-BANK.md`. For each supplied transcript/screenshot, record exact input, conversation context, answer summary, returned URLs, citation relevance and outcome.

If the user has not supplied manual evidence for an item, mark the result `NOT RUN` or behavior `UNKNOWN`. Never present a predicted answer as an observation. Public documentation about OptiBot features is `DOCUMENTED`, not `OBSERVED`.

Do not click approval or execute actions that create/update/delete/publish account content. Stop at an approval card unless an isolated disposable account and explicit user authorization are available.

### Step 4 — Build the intent and scope model

Cluster questions into intents. For every intent include example utterances, required knowledge, likely source category, expected answer shape, citation expectation, fallback/clarification case and evidence status.

Separate:
- requirements explicitly imposed by the take-home;
- behavior observed in the reference bot;
- behavior documented by public sources;
- inferred design ideas;
- unknowns.

The assignment's mandatory system prompt is authoritative for the mini-clone. Real OptiBot actions such as account lookup, screen status changes, playlist/schedule creation, publishing and ticket creation are not implementation scope unless the assignment or user explicitly adds them.

### Step 5 — Write exact deliverables

Create/update only these files:

1. `docs/business/bot-discovery.md`
2. `docs/business/conversation-observations.md`
3. `docs/business/test-matrix.md`
4. `docs/business/source-catalog.md`
5. `docs/business/open-questions.md`
6. `docs/business/scope-boundary.md`

Use section definitions in `docs/BA-DISCOVERY-PROMPT.md` and reusable templates in `docs/templates/`.

### Step 6 — Cross-check

- Every statement of product behavior has a source/evidence label.
- Every assignment MUST maps to a page/section in the assignment extraction.
- Every `OBSERVED` result points to user-supplied evidence.
- Every `DOCUMENTED` result points to an official URL or assignment section.
- Inferences and unknowns remain explicitly labeled.
- The six documents link to each other using stable IDs.
- No private identifiers, credentials or sensitive account data are included.

## Stop conditions

Stop and report a blocker if the assignment source is absent, the public source cannot be accessed, or the user asks for conclusions that depend on private OptiBot behavior but no transcript/screenshot is available. Continue with the independently verifiable parts; do not fabricate.

## Completion report

Report: source files read; pages/categories/articles examined; assignment requirements extracted; evidence records by type; manually observed tests vs. NOT RUN; unknowns; out-of-scope capabilities; files created/updated; and the next action (`human review`, then `$kb-init`). Do not automatically invoke the next skill.
