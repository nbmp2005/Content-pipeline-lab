# Proposed Tech Stack — OptiBot Mini-Clone

**Status: PROPOSED, not an accepted architecture decision.** Confirm choices during `sdd-plan` and record accepted decisions in `kb/ADR/`.

## 1. Assignment-driven constraints

- Python script uploads Markdown files to an AI service through an API.
- The target platform may be OpenAI or Gemini.
- The assistant uses the exact system prompt from the assignment.
- At least 30 Help Center articles are scraped and converted to Markdown.
- The scraper/uploader runs once daily, detects new/updated articles, and uploads only the delta.
- Docker execution runs once and exits successfully.
- The job exposes logs or a last-run artifact.

## 2. Proposed MVP stack

| Concern | Proposal | Rationale / caveat |
|---|---|---|
| Language | Python 3.12+ | Strong API, parsing, testing and AI SDK ecosystem; confirm supported runtime |
| Source API | Public Zendesk Help Center API | Structured article data and pagination; verify exact endpoints against official docs and live responses |
| HTTP client | `httpx` | Timeouts, status handling, testable client boundary |
| HTML parsing | `beautifulsoup4` + `lxml` | Clean article body while preserving meaningful structures |
| Markdown conversion | `markdownify` or equivalent | Convert HTML to Markdown; test headings, links, lists and code blocks |
| Configuration | `pydantic-settings` or `python-dotenv` | Read environment variables; no secrets committed |
| Hashing | Python `hashlib.sha256` | Deterministic content-change detection |
| Local sync state | SQLite or JSON manifest | Choose after considering atomicity, concurrent runs and persistence |
| AI provider | Gemini File Search **or** OpenAI Responses API + File Search | Choose one; do not implement both for the MVP |
| Tests | `pytest`, HTTP mocking (`respx` for httpx) | Offline and deterministic unit/integration tests |
| Lint/format | `ruff` | Small Python toolchain |
| Container | Docker | Reproducible one-shot execution |
| Scheduler | Railway Cron Job or another supported scheduler | Verify persistent volume, runtime limits, plan costs and logs before choosing |

## 3. AI provider decision

### Option A — Gemini File Search

Use the current Google GenAI SDK and current supported API flow. Verify the exact API/SDK method signatures against the official documentation at implementation time. Do not copy deprecated examples blindly. Confirm free-tier availability, quotas, retention/data-use terms, indexing status semantics, deletion/replacement behavior, citations, and chunk configuration.

Official docs: <https://ai.google.dev/gemini-api/docs/file-search>

### Option B — OpenAI Responses API + File Search

Use the current Responses API and File Search tool with a vector store. Do not use the retired Assistants API, Threads or Runs. Verify current SDK method signatures and file/vector-store lifecycle behavior.

Official docs: <https://developers.openai.com/api/docs/guides/tools-file-search>

### Decision criteria

Compare: API upload requirements, retrieval/citation quality, SDK stability, file update/delete support, indexing-state visibility, ability to preserve `Article URL:` citations, quota/cost, data-use/privacy terms, and implementation time.

Do not select a provider solely because the UI looks easier. Do not assume a free web UI implies free API use.

## 4. Chunking strategy

Treat chunking as an explicit design choice. Compare:

- provider-managed chunking of whole Markdown articles;
- application-managed section-aware chunking, followed by provider indexing.

If application-managed chunking is chosen, retain the original Markdown article and record each generated chunk's article ID, title, section heading, canonical URL and chunk ordinal. Avoid accidental double chunking. Verify the provider's actual limits/configuration. Do not claim provider-internal chunk counts unless reported by the provider.

Do not lock chunk size/overlap until representative articles are inspected and a small retrieval experiment is performed. Any numeric defaults must be marked as initial experimental settings, not universal best practice.

## 5. Incremental synchronization requirements

The sync design must explain:

- stable source article identity (`article_id` + locale);
- canonical content serialization before hashing;
- whether `updated_at`, `edited_at`, ETag or API incremental endpoints can reduce full scans;
- add/update/skip/delete policy;
- mapping from source article to provider file/document IDs;
- remote delete/replace semantics;
- indexing completion and failure recovery;
- state commit only after remote success;
- persistent state across scheduled runs;
- safe retry after partial failure.

Do not treat a changed article hash as success until the new provider document is indexed and the old provider document is handled according to the approved replacement policy.

## 6. Deployment recommendation

Use a one-shot Docker container and a scheduled-job platform. Before choosing a host, verify current support for scheduled execution, persistent storage, environment secrets, logs, runtime limits and pricing. If the chosen host does not provide persistent disk to scheduled jobs, use a durable external state store instead of a local JSON/SQLite file.

## 7. Explicit non-requirements unless approved

- React/Next.js frontend;
- FastAPI server;
- PostgreSQL for MVP;
- custom embedding model;
- self-hosted vector database;
- full OptiSigns account/product API integration;
- multi-provider abstraction beyond what is needed to isolate one provider adapter.
