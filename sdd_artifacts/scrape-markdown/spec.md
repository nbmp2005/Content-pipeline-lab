# Scrape & Markdown

**Feature:** `scrape-markdown`
**Status:** Approved by the project owner
**Created:** 2026-12-20 (workspace date)
**Owner:** Project owner
**Inputs:** [Assignment, §1, pp. 2–3](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=2), [approved BA direction](../../docs/business/scope-and-requirements.md#approved-ingestion-direction), [approved KB](../../kb/INDEX.md), and the current feature request.

## Outcome and scope

Produce a local corpus of clean Markdown files from the public OptiSigns Help Center. A project operator starts a Python ingestion run with a development/test limit or requests the full public English corpus. Each successful article yields a Markdown file and recoverable source metadata for later use.

This single feature owns discovery, normalization, file output and their failure reporting. AI-provider selection, vector-store upload, embeddings, assistant configuration, daily delta synchronization, persistent sync state, Docker, cloud deployment, and private or account operations are outside its scope. The [prescribed assistant prompt](../../docs/business/scope-and-requirements.md#prescribed-system-prompt) remains authoritative for the later assistant feature.

## Scenarios

| Story | Priority | Operator need | Independent acceptance check |
| --- | --- | --- | --- |
| US-01 | P1 | Retrieve all public English articles or a small configurable subset. | Run against the same mocked paginated listing in full and limited modes. Verify request sequence and selected identities using AC-001 and AC-002. |
| US-02 | P1 | Get one usable Markdown file per successfully processed article with its original source metadata. | Process a rich article fixture and inspect the published file and metadata using AC-003 and AC-004. |
| US-03 | P1 | Know whether input or conversion problems left a run incomplete. | Inject a bad article on an otherwise readable page and an exhausted source retry in separate fixture runs. Verify outputs and reported outcomes using AC-005 and AC-006. |

## Requirements and traceability

Every requirement below is **MUST**. The source column identifies assignment, approved project or repository evidence.

| ID | Observable behavior | Acceptance | Source |
| --- | --- | --- | --- |
| FR-001 | Retrieve public `en-us` articles through the anonymous OptiSigns Zendesk REST listing. In full mode, follow returned cursors to the final page. Use article ID plus locale as the unique source key. | AC-001 | [REQ-02 and approved corpus scope](../../docs/business/scope-and-requirements.md#approved-ingestion-direction), [source-ingestion module](../../kb/modules/source-ingestion.md) |
| FR-002 | Support a configurable positive article limit for development and testing and an uncapped full-corpus mode. A limit caps distinct, valid source articles selected for normalization. | AC-002 | [Approved corpus scope](../../docs/business/scope-and-requirements.md#approved-ingestion-direction) |
| FR-003 | Preserve article ID, locale, title, source `html_url` as canonical URL, required `updated_at`, and supplied `edited_at` and `created_at` as separate values. Preserve supplied section ID where available under the KB contract. Never substitute invented values for missing metadata. | AC-003, AC-005 | [Source article contract](../../kb/contracts/source-article.md), [normalized article contract](../../kb/contracts/normalized-article.md) |
| FR-004 | Convert HTML to non-empty UTF-8 Markdown. Preserve meaningful article text, headings, lists, links, tables and code blocks. Retain the targets of relative links and in-page links. Remove clearly irrelevant navigation, advertising and repeated site chrome. | AC-004, AC-005 | [Assignment §1](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=2), [normalization module](../../kb/modules/article-normalization.md) |
| FR-005 | Save one Markdown file per successfully normalized source key under `data/articles/`, with the preserved metadata recoverable for that file. Distinct keys with the same title must produce separate files. | AC-003, AC-004, AC-005 | [Assignment §1, p. 3](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=3), [normalization module](../../kb/modules/article-normalization.md) |
| FR-006 | Retry transient listing failures within a finite bound. Report page failures, per-article validation or normalization failures, and write failures. Continue with independent valid records when possible and keep completed files. Report when the run is incomplete. | AC-005, AC-006 | [Source-ingestion module](../../kb/modules/source-ingestion.md), [normalization module](../../kb/modules/article-normalization.md), [constitution](../../kb/CONSTITUTION.md) |
| NFR-001 | Ingestion needs no private credentials. Treat article HTML as untrusted data. Verify behavior with offline fixtures and focused Red → Green → Refactor evidence before claiming completion. | AC-001, AC-004, AC-007 | [Repository instructions](../../AGENTS.md), [constitution](../../kb/CONSTITUTION.md) |

## Acceptance criteria

| ID | Given | When | Then |
| --- | --- | --- | --- |
| AC-001 | A mocked public listing spans multiple pages, with one repeated source key and one out-of-scope locale | The operator requests the full corpus | The run follows each returned cursor link until the final page, sends no account credentials, and selects each eligible `en-us` key once. |
| AC-002 | A mocked listing has more distinct valid English records than a configured limit, including a duplicate before the cutoff | The operator runs with that limit | Exactly the capped number of distinct eligible records is selected in listing order and no further page is requested once the limit is reached. The result identifies an intentional limit. Invalid limit values are reported before fetching. |
| AC-003 | Two valid English records have the same title, distinct article IDs, and known source metadata. One omits optional timestamps | They are processed | Two separate Markdown files are saved. Each file can be matched to its original ID, locale, title, URL and timestamps. Supplied optional fields are preserved and missing optional fields remain unset. |
| AC-004 | An HTML fixture contains nested headings and lists, a code block, a meaningful table, relative and fragment links, useful text, and identifiable navigation and ads | The article is normalized and written | The file is readable UTF-8 Markdown with equivalent meaningful structure, intact code text, and link targets that still refer to the intended destinations. Fixture markers for navigation and advertising are absent. Article text has no effect on pipeline control. |
| AC-005 | Readable pages contain a mix of valid articles and articles with missing required metadata, blank or unusable bodies, or a storage write failure | The run processes those records | Independent valid records are saved. Each failed record is identified by available source key and failure stage or reason, and no partial file is reported as successfully saved. The summary reports distinct eligible selections, saved articles and failures. |
| AC-006 | A later page returns a transient timeout or throttling response, or pagination returns a repeated or missing next cursor while more results are indicated | The run encounters the problem | Transient faults are retried within the configured policy, respecting a supplied `Retry-After` for throttling. After exhausted retries or a cursor defect, the run terminates with an incomplete outcome and reason and keeps files already saved. A successful retry resumes from that page. |
| AC-007 | Approved behavior-changing tasks are ready for implementation | Changes are verified | Focused offline checks record a valid RED failure, then GREEN and relevant regression results. Any live acceptance run is separate and opt-in. |

## Success criteria

| ID | Measure | Trace |
| --- | --- | --- |
| SC-001 | Submission evidence shows at least **30 distinct public English articles successfully saved as non-empty Markdown files** with recoverable source metadata. | [REQ-02, assignment §1](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=2), FR-003, FR-005 |
| SC-002 | Offline testing proves uncapped pagination, limit enforcement, structure preservation and honest partial-run reporting. The observed corpus count is a discovery snapshot. | AC-001, AC-002, AC-004–007, [source survey](../../docs/business/source-analysis.md#public-english-corpus-survey) |

## Edge cases and data

- A repeated source key does not consume the limit or produce another document. An empty terminal page ends discovery if the API reports no more results. A missing or repeated cursor on a nonterminal page is a source failure.
- Source article means the validated source key, title, canonical URL, locale, HTML body and source timestamps. Normalized article means the corresponding Markdown and retained metadata suitable for deterministic comparison later. A run outcome records selection, successful saves, failures and whether enumeration was complete, intentionally capped or incomplete.
- If a normalization or write failure affects one article, other independent records may still complete. The run exposes the failure even when it saves usable files.

## Assumptions, dependencies and risks

| ID | Item | Disposition |
| --- | --- | --- |
| ASM-001 | A development cap applies to distinct valid source records selected before normalization. A later conversion or write failure still uses its selected slot. A partial run may therefore save fewer files than the cap. | Approved by the project owner. Report partial failures honestly. Submission evidence must demonstrate at least 30 successful saves. |
| RISK-001 | The public Help Center can return throttling, transient errors or malformed pagination. | FR-006 bounds retries and exposes incomplete runs. The current source behavior is recorded in [public API evidence](../../docs/business/source-analysis.md#public-api). |
| RISK-002 | Article HTML varies. Over-aggressive cleanup could lose content or break links. | AC-004 uses representative fixtures, including conversion of relative and fragment links. |

The public Zendesk API and approved ingestion/normalization contracts are the only upstream dependencies. Filename and metadata encoding, runtime limit interface, retry parameters and parser choice remain for technical planning. This specification has no open business blocker.
