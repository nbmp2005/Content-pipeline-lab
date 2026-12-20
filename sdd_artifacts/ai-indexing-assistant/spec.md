# Feature 02 — AI Indexing & Assistant

**Feature** `ai-indexing-assistant` · **Status** Draft for approval · **Date** 2026-12-20 · **Owner** Project owner

**Inputs** [Assignment §§2–3](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=3), [approved discovery](../../docs/business/scope-and-requirements.md), [Feature 01 evidence](../scrape-markdown/reports/implementation-notes.md), [Gemini smoke test](../../docs/references/gemini-file-search-smoke.md), and the project owner’s Feature 02 direction.

## Outcome and scope

An operator runs `main.py` once to scrape and normalize articles, automatically upload the Markdown, and see how many documents are ready for retrieval. A support user asks a question in Google AI Studio and receives guidance backed by canonical Help Center URLs from that store.

Feature 02 covers store setup, initial API upload, indexing confirmation, and the grounded assistant. Feature 03 owns incremental comparison, document replacement, and durable sync state. Feature 04 owns Docker, cloud deployment, scheduling, and reviewer-accessible daily logs. Account access, execution of product actions, and a custom UI are outside scope.

## Scenarios

| ID | Priority and group | Independent verification |
| --- | --- | --- |
| US-01 | P1 · Store and configuration | With a fake provider, verify reuse of a configured store, creation when no store is specified, and a sanitized failure for invalid configuration. AC-001. |
| US-02 | P1 · Document upload and indexing | Submit fixture Markdown to a fake provider. Verify provenance, managed chunking, and separate confirmed, failed, and unresolved outcomes. AC-002–003. |
| US-03 | P1 · Assistant and pipeline integration | Run the batch entry point with mocked stages. Independently verify prompt and citation behavior offline, then run the YouTube check in AI Studio when live access works. AC-004–006. |

## Requirements and traceability

| ID | Requirement | Source and acceptance |
| --- | --- | --- |
| FR-001 | The operator MUST be able to configure Gemini through environment variables or the local `.env`. Reuse the configured File Search Store or create one when no store is specified. If the configured store cannot be used, report the error without silently creating a replacement. Use the official `google-genai` Python SDK. | Assignment REQ-04 and REQ-08, owner decision · AC-001 |
| FR-002 | The pipeline MUST upload Feature 01 Markdown through the API, keeping article ID, locale, title, canonical URL and source timestamps associated with the document. Use Gemini-managed chunking and embeddings with initial settings of 512 tokens, 100 overlap and `gemini-embedding-001` for a new store. Reuse requires compatible store configuration. Explain the chunking strategy in the README. | Assignment REQ-04, owner decision, [indexed document contract](../../kb/contracts/indexed-document.md) · AC-002 |
| FR-003 | The pipeline MUST track each submitted document through indexing and count only documents confirmed ready for retrieval as indexed. Report indexed, failed, and unresolved outcomes separately. Report provider-confirmed chunk counts when available and disclose unavailable counts explicitly. | Assignment REQ-04, owner decision, [run report contract](../../kb/contracts/run-report.md) · AC-003–004 |
| FR-004 | A single `main.py` run MUST connect scraping, Markdown output, and upload. Respect Feature 01’s article limit and discovery status. Use the Markdown successfully saved by the current batch and report partial results and an unsuccessful exit when the requested batch cannot complete. | Assignment REQ-06 batch entry point, owner decision, [initial-ingestion flow](../../kb/flows/initial-ingestion.md) · AC-004 |
| FR-005 | The assistant MUST use the [prescribed system prompt verbatim](../../docs/business/scope-and-requirements.md#prescribed-system-prompt), answer only from indexed documents, and cite supporting canonical URLs on up to three `Article URL:` lines. For missing evidence, state the limitation. | Assignment REQ-03, [assistant flow](../../kb/flows/answer-support-question.md), discovery OBS-01 and OBS-05 · AC-005 |
| FR-006 | The submission MUST include a Google AI Studio screenshot of a correct answer to the exact question “How do I add a YouTube video?” with the cited article URL visible. The assistant MUST use the API-populated store. | Assignment REQ-03–05, [EVAL-01](../../docs/business/chatbot-evaluation.md#representative-questions) · AC-006 |
| NFR-001 | Configuration and diagnostic output MUST protect secrets. A credential or billing denial MUST be surfaced with a sanitized reason. Billing changes or paid charges require approval. | Assignment REQ-08, owner decision, [constitution](../../kb/CONSTITUTION.md) · AC-001, AC-003 |
| NFR-002 | Indexing waits MUST be bounded. A timeout or ambiguous result MUST stay unresolved until confirmed. Reconcile an ambiguous submission before repeating a write. Keep implementation within the three groups above and record RED, GREEN and refactor/regression evidence using offline tests. Live validation MUST be separate and authorized. | Owner decision, [provider contract](../../kb/contracts/provider-adapter.md), [repository rules](../../AGENTS.md) · AC-003, SC-001 |

## Acceptance criteria

| ID | Given | When | Then |
| --- | --- | --- | --- |
| AC-001 | Valid credentials with either a usable configured store or no store, plus cases with a missing credential or unusable configured store | The operator starts a run | The configured store is reused or a new store is created as applicable. Invalid configuration fails before uploading and output omits secrets. |
| AC-002 | Saved Markdown with its source metadata | The uploader submits it | An API submission carries the article content, provenance and approved chunking settings. A new store uses `gemini-embedding-001`. The canonical URL remains in the indexed input. |
| AC-003 | Provider responses covering ready, failed, pending, ambiguous, or denied outcomes | The job checks indexing and reports | Only confirmed ready documents count as indexed. Failures contain a sanitized stage and reason when available. Unresolved outcomes remain separate. Actual chunk counts are reported only when confirmed and otherwise marked unavailable. |
| AC-004 | A limited batch with current-run outputs, a stale file, and a source, save or indexing failure | `main.py` runs once | Only current-run successfully saved Markdown is eligible for submission. An article-level failure leaves other eligible articles processable. The summary distinguishes discovery completeness, saved Markdown, and indexing results. Full success exits zero and partial or failed runs exit nonzero. |
| AC-005 | The exact prompt and fixtures containing either relevant evidence or no support | The assistant receives the question | Supported guidance is traceable to the evidence and links to the canonical article, with at most five bullets and three citation lines. Missing evidence yields a limitation without an unsupported instruction or fabricated citation. |
| AC-006 | The YouTube guide is confirmed indexed and the Gemini store is accessible in AI Studio | A reviewer asks “How do I add a YouTube video?” | The screenshot shows the question, supported steps to open the YouTube app, paste the video URL and save, and the canonical URL for article `360051014713`. API-only output does not satisfy the screenshot requirement. |

## Data, dependencies and success

- **Data.** Normalized article with source key, Markdown and provenance. Store reference. Per-article indexing outcome with provider references when known. Batch counts and discovery outcome. Assistant answer with canonical citation URLs. [KB contracts](../../kb/contracts/README.md)
- **SC-001 · Offline.** Pass independent tests for US-01–03 with RED, GREEN and regression evidence before live acceptance. [Repository rules](../../AGENTS.md)
- **SC-002 · Live.** For the submission run, show at least 30 distinct successfully saved articles per REQ-02 and record how many are confirmed indexed under REQ-04. Capture AC-006 and document the chunking strategy and provider count limitations. Full-corpus indexing depends on provider limits and cost. [Assignment extraction](../../docs/business/scope-and-requirements.md#assignment-requirements)
- **RISK-001 · Blocked pending integration validation.** The guide failed indexing in both smoke stores. A 45-byte plain-text fixture with default chunking also reached `STATE_FAILED`. Bare generation on 3.1 and 2.5 Flash-Lite, a 2.5 Flash-Lite File Search query, and standalone text embedding returned `403 PERMISSION_DENIED` with a project Free Tier availability error. Direct attachment of the existing store in AI Studio and the screenshot remain unverified. These outcomes do not establish the cause of asynchronous indexing failures. Recheck during authorized integration testing. Live acceptance remains pending. [Prior smoke evidence](../../docs/references/gemini-file-search-smoke.md) · Follow-up diagnostic results are in ignored local `.cache/gemini-smoke/focused-diagnostic.json`.
- **Open for the plan.** Define the configuration names, bounded polling and reconciliation behavior, and how the provider UI uses the API-populated store. Use the [Feature 01 Markdown contract](../scrape-markdown/contracts/markdown-output.md) as input.
