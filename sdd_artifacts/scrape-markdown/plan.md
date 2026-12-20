# Technical plan

**Feature:** `scrape-markdown`
**Status:** Proposed, awaiting approval
**Scope:** [Approved specification](spec.md), REQ-02. Local Python batch only. AI providers, indexing, assistant configuration, delta sync, persistent sync state, Docker and deployment are deferred.

## Context and design

Use Python 3.12, one synchronous HTTPX client, Beautiful Soup with the standard `html.parser`, and markdownify. Use page-sized processing and an in-memory set of accepted article keys. The only durable output is Markdown. [Alternatives, versions and references](research.md)

| Proposed location | KB responsibility and requirements |
| --- | --- |
| `main.py` | Validate CLI inputs, coordinate a run, report final counts and exit status. FR-002, FR-006 |
| `src/source_ingestion.py` | List and validate public articles, follow cursors and retry transient requests. FR-001–003, FR-006 |
| `src/article_normalization.py` | Clean article HTML, normalize links, serialize metadata and Markdown, and publish files. FR-003–006 |
| `tests/`, `tests/fixtures/` | Focused offline tests. NFR-001 |

## Data flow and trust boundaries

1. Validate `--article-limit` as a positive integer if supplied and confirm the output folder is usable. With no limit, run to cursor exhaustion. Request `page[size]=100` from the anonymous `en-us/articles.json` endpoint. Follow trusted HTTPS next links on the same OptiSigns Help Center article-list route, including Zendesk's extensionless variant. Do not follow redirects. Reject broken or repeated cursors. [Listing contract](contracts/source-listing.md)
2. Validate identity, required metadata and body before selection. Skip out-of-scope locales and repeated accepted keys. **ASM-001 is accepted.** Each distinct valid article selected consumes one limit slot, even when normalization or saving fails. Finish processing the selected article, then stop once the cap has been reached. [Data model](data-model.md)
3. Parse the article body. Remove clearly identified chrome, advertising and non-content active elements. Resolve meaningful relative links and bare fragments against `html_url`, retaining path, query and fragment as applicable. This keeps links useful from a local file even when a Zendesk anchor differs from a Markdown heading slug. Leave safe absolute destinations intact. Skip unsafe link schemes while retaining useful label text. Convert using fixed options and preserve meaningful structure and code whitespace. Treat body text as data and make no requests for assets or links. [Output contract](contracts/markdown-output.md)
4. Serialize stable metadata and a visible `Article URL:` line above the Markdown body. Use UTF-8, LF and fixed field order. Include no run-generated timestamps or local paths. Write to a temporary file in the output directory and replace only the target `en-us-<article-id>.md` after the temporary write succeeds. Increment the saved count after the replacement. [Output contract](contracts/markdown-output.md)

## Runtime, observability and recovery

- Run the batch locally through `main.py` with no credentials. Use `data/articles/` by default and a separate output folder for development or submission evidence. Unrelated files and articles absent from a run stay in place. There is no migration or persistent progress state.
- Proposed request policy uses a 10-second HTTPX timeout per phase and at most three attempts per page. Retry connection failures, timeouts and HTTP 429, 500, 502, 503 or 504. Use a one- then two-second delay unless a valid `Retry-After` on 429 or 503 requests a longer delay. Honor delays up to 30 seconds. For a longer delay, end the listing as incomplete and report the server's requested wait. Never retry early. Keep earlier saves if a source page becomes unrecoverable.
- Continue after independently recoverable record, normalization or file errors. Log stage, available source key and reason without raw body text, credentials or cursor tokens. Summarize pages read, unique valid records selected, files saved, article failures, source errors and listing termination. Exit 0 only for a run without failures that reaches the final cursor or intentional cap. Use exit 1 for a failed or partial run and exit 2 for invalid CLI input. [Run model](data-model.md)
- Submission evidence uses one explicit live run against the public API, a fresh output directory and a saved-file count of at least 30. The live snapshot is variable. Verify offline behavior before running against the live source.

## Constitution and sequence

[Constitution](../../kb/CONSTITUTION.md) gates behavior changes on approved specification, plan and tasks with RED, GREEN and refactor/regression evidence. The main risks are throttling, changing corpus size, awkward HTML structures and lost link or code fidelity. Use one sequential reader and one normalizer, with no database, concurrency, custom parser or retry framework.

Implement after approval in this order. First cover source pagination, limit and failure behavior with offline fixtures. Then cover Markdown, links, deterministic output and file failures. Finish with a mocked batch run and separate live acceptance evidence. [Test plan](test-plan.md) · [Quickstart](quickstart.md) · [Plan checklist](checklists/plan.md)
