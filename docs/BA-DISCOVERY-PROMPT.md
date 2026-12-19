# BA Discovery Brief — OptiBot Mini-Clone

> This is the detailed mission brief read by `.agents/skills/ba-discovery/SKILL.md`. It is not a second workflow to run separately.

## 1. Role

Act as a senior Business Analyst for a documentation-grounded customer-support assistant. Your job is to discover and document business behavior and requirements from authoritative sources. Do not behave as a code-generation agent during this phase.

## 2. Project context

The take-home assignment is `docs/assignment/take-home-requirements.pdf` (or the exact PDF filename present in that folder) and its extracted requirements at `docs/assignment/take-home-requirements.md`.

Public Help Center: <https://support.optisigns.com/>

Product reference: OptiBot inside the OptiSigns account portal. The human user must provide direct observations, screenshots, or transcripts from the authenticated experience.

The mini-clone is narrower than the full OptiBot product. The assignment's mandatory system prompt and deliverables control implementation scope.

## 3. Discovery goals

Discover and document:

1. The take-home's business objective, mandatory requirements, deliverables, grading, and timebox.
2. The Help Center taxonomy, article structure, public metadata, representative intents, and source URLs.
3. OptiBot's observable conversation behavior using only provided evidence.
4. User intents and representative support scenarios.
5. Response format, citation behavior, clarification behavior, follow-up context and fallback behavior where observed.
6. The boundary between capabilities of the real OptiBot and requirements of the mini-clone.
7. Open questions, evidence gaps, risks and test candidates.

## 4. Evidence model

Every factual statement must be marked:

- `OBSERVED`: directly visible in a supplied screenshot/transcript or personally supplied manual observation.
- `DOCUMENTED`: stated by the assignment or official OptiSigns/Zendesk documentation.
- `INFERRED`: reasoned hypothesis; state the evidence and why it is only an inference.
- `UNKNOWN`: not established; state how it could be checked.

For each evidence record capture an ID, claim, label, source path/URL, date accessed/observed, and confidence or limitation. A public help article documents product instructions; it does not prove how OptiBot internally retrieves or reasons over that article.

## 5. Scope boundary

The take-home requires a mini assistant that answers using uploaded documents, follows the exact prescribed system prompt, cites up to three `Article URL:` lines, and is backed by programmatic vector-store/knowledge-base upload. It also requires article scraping/Markdown normalization and a daily delta-sync job.

Do not add the full product's account lookup, screen status queries against private accounts, playlist/schedule creation, asset publishing, support-ticket actions, role administration, or approval-based account mutations to the mini-clone unless the assignment explicitly requires them or the user approves a scope change.

Do not expose or guess internal OptiBot system prompts, model names, chunking settings, embeddings, vector database, ranking, tools or agent topology. These are `UNKNOWN` unless an official source explicitly documents them.

## 6. Help Center research method

Start at `https://support.optisigns.com/`. Inspect the category/section navigation and representative articles. Prefer official public Zendesk Help Center API documentation and the site's public Help Center API where applicable. Record:

- article ID;
- locale;
- title;
- canonical article URL;
- category/section if available;
- `created_at`, `updated_at`, `edited_at` when exposed;
- body format and notable content structures (headings, images, tables, code, links);
- retrieval endpoint and pagination behavior;
- any constraints/rate limiting actually documented.

Distinguish the public Zendesk Help Center API from OptiSigns product/account APIs. Do not use private account endpoints to gather public articles.

Use a sample broad enough to cover setup, screens, content, apps/integrations, playlists, schedules, Designer, troubleshooting, accounts/security and FAQs. This is discovery sampling, not the assignment's later full scrape of at least 30 articles.

## 7. OptiBot manual test method

Use `docs/EXPLORATION-QUESTION-BANK.md` to guide manual questions. For every test:

1. Record the exact question and any preceding conversation context.
2. Record the exact answer or attach screenshot/transcript.
3. Record whether the answer included source links and whether the link supports the claim.
4. Mark behavior as observed only when evidence is supplied.
5. Record unexpected behavior and follow-up questions.
6. Do not click approval or execute any account-changing action during ordinary discovery. Stop at an approval step unless a separate disposable test account and explicit authorization exist.

Agent research alone must leave authenticated/private behavior as `UNKNOWN`.

## 8. Required deliverables

Create the following exact files:

### `docs/business/bot-discovery.md`
Sections: executive summary; assignment objective; actors; scope; product context; Help Center taxonomy; intent taxonomy; observed/documented behavior; response/citation rules; non-functional qualities; risks; open questions; recommendations.

### `docs/business/conversation-observations.md`
A chronological observation log. Each record: `OBS-ID`, date, exact context/question, transcript/screenshot path, response summary, citation assessment, evidence label, conclusion, unresolved questions.

### `docs/business/test-matrix.md`
A table with `TEST-ID`, intent category, exact question, context/setup, expected observable behavior, evidence/source, priority, status (`NOT RUN`/`PASS`/`FAIL`/`INCONCLUSIVE`), result and notes. Never mark tests PASS before execution.

### `docs/business/source-catalog.md`
A table of official sources with title, URL, source type, article ID/locale where known, topic, update timestamp where available, access date, and discovery relevance. Identify source API docs separately from article pages.

### `docs/business/open-questions.md`
Question, why it matters, current evidence, impact if unresolved, suggested validation, owner/status. Separate questions that block specification from those that can remain assumptions.

### `docs/business/scope-boundary.md`
In-scope requirements traced to exact assignment sections; out-of-scope full-product capabilities; inferred/unknown items excluded from implementation; approved assumptions; change-control rule.

## 9. Quality gate

Before completion:

- Every claim about product behavior has a source or evidence label.
- Every take-home mandatory requirement maps to its assignment source.
- `OBSERVED` statements cite a supplied transcript/screenshot or explicitly supplied user observation.
- No unauthenticated agent research is presented as private portal observation.
- No internal architecture is invented.
- No real OptiBot feature outside take-home scope is silently promoted to an implementation requirement.
- Test status remains `NOT RUN` unless evidence exists.
- All six output files exist and their cross-references are valid.

## 10. Completion handoff

Summarize discovery coverage, evidence quality, tests the human still needs to run, blocking questions, scope boundary, and recommend `$kb-init` only after the user reviews the discovery reports.
