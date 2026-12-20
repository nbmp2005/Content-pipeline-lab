# Feature 03 — Incremental Sync

**Feature** `incremental-sync` · **Status** Draft for approval · **Date** 2026-12-20 · **Owner** Project owner

**Inputs** [Assignment §3, p. 4](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=4), [approved discovery and content comparison](../../docs/business/scope-and-requirements.md#approved-ingestion-direction), [sync state contract](../../kb/contracts/sync-state.md), [Feature 02 live evidence](../ai-indexing-assistant/reports/implementation-notes.md#t010--patched-live-answer-and-submission-batch--2026-12-20), and the owner’s Feature 03 direction.

## Outcome and scope

An operator starts a one-shot sync with `main.py`. The run reuses the existing public English scraper, Markdown normalizer and Gemini uploader. It compares current articles with the last confirmed indexed versions, uploads the delta, and leaves durable state and a run summary for the next execution. The development article limit remains available.

Within this feature, replacement retires an identified outdated version of an article still present at the source. Deletion of removed source articles, Docker, cloud deployment and scheduling are outside scope. Account management and a custom UI are outside scope. The [verbatim assignment system prompt](../../docs/business/scope-and-requirements.md#prescribed-system-prompt) remains in force. The Google AI Studio screenshot is still an outstanding submission requirement.

## Scenarios

| ID | Priority and group | Independent verification |
| --- | --- | --- |
| US-01 | P1 · Persistent State & Change Detection | Start with a confirmed manifest and a store containing pre-existing active documents. Verify deterministic classification, persistence and safe treatment of unknown hashes. AC-001–002. |
| US-02 | P1 · Delta Upload & Replacement | Script Gemini responses for a new article, a changed article and an interrupted replacement. Verify remote operation order and recovery without duplicate uploads. AC-003–004. |
| US-03 | P1 · Pipeline Integration & Validation | Run the entry point with offline fixtures twice, including a partial failure, and reconcile reported outcomes with actual saves, uploads and persisted state. AC-005–006. |

## Requirements and traceability

| ID | Requirement | Source and verification |
| --- | --- | --- |
| FR-001 | The sync MUST use article ID and locale as source identity. It MUST compare deterministic content hashes to distinguish new, updated and unchanged articles. Persist a simple JSON manifest scoped to the target store, with confirmed hashes and document references across runs. | Assignment REQ-07, owner decision, [sync state contract](../../kb/contracts/sync-state.md) · AC-001 |
| FR-002 | The first run against an existing store MUST account for pre-existing documents before deciding what is new. The observed 31 active documents establish identity and status only. An existing hash may be recorded only when trusted evidence ties the exact indexed content to the specific remote document. Preserve and report unmatched or ambiguous versions as unresolved. | Owner decision, [Feature 02 inventory](../ai-indexing-assistant/reports/implementation-notes.md#t010--patched-live-answer-and-submission-batch--2026-12-20) · AC-002 |
| FR-003 | The sync MUST upload only articles classified as new or changed and skip unchanged articles. For an update, confirm the replacement document is active before retiring the exact older document for that source key. Advance the confirmed manifest entry only after indexing and the required replacement operations succeed. | Assignment REQ-07, owner decision, [daily sync flow](../../kb/flows/daily-delta-sync.md) · AC-003 |
| FR-004 | The sync MUST preserve enough pending evidence to recover from interruption or an ambiguous provider response. Reconcile the previous attempt before another write. If the outcome remains unknown, keep it unresolved and preserve the last confirmed entry. Pending recovery evidence is separate from confirmed sync state. | Owner decision, [recovery flow](../../kb/flows/recover-failed-sync.md) · AC-004 |
| FR-005 | `main.py` MUST run the existing scrape, normalize and Gemini upload stages as a one-shot delta job. A capped or incomplete scan MUST preserve state for unseen articles and authorize no removals. | Assignment REQ-06–07, owner decision, [incremental sync module](../../kb/modules/incremental-sync.md) · AC-005–006 |
| FR-006 | The run MUST report discovered, added, updated, skipped, failed, unresolved and confirmed indexed counts, with discovery completeness and useful sanitized failure details. Count adds and updates only after the confirmed state transition. Report a nonzero status when required work fails or remains unresolved. | Assignment REQ-07, owner decision, [run report contract](../../kb/contracts/run-report.md) · AC-005–006 |
| NFR-001 | A failed manifest write or overlapping run in the same scope MUST preserve the last readable confirmed state and prevent duplicate uploads. Keep credentials out of the manifest and logs. Real destructive provider actions require explicit authorization. | [Repository instructions](../../AGENTS.md), [incremental sync module](../../kb/modules/incremental-sync.md), owner decision · AC-003–004, AC-006 |
| NFR-002 | Use focused offline RED → GREEN → refactor tests for behavior changes. Any live validation MUST be separate and explicitly authorized. | Owner decision, [constitution](../../kb/CONSTITUTION.md) · SC-001 |

## Acceptance criteria

| ID | Given | When | Then |
| --- | --- | --- | --- |
| AC-001 | A store-scoped manifest and fixtures for a new key, an existing key with changed content and an existing key with matching content | The source is scanned and compared | Each article is classified once. Matching content remains unchanged across process restarts, and state from another store is excluded. |
| AC-002 | A store inventory with 31 active articles and no trusted hashes, plus fixtures with verified prior content, ambiguous matches and a genuinely new key | The first sync accounts for existing documents | Verified evidence may establish a baseline. Existing documents with unproven or ambiguous content are reported unresolved and preserved without an automatic upload or retirement. The distinctly new article remains eligible. |
| AC-003 | New and changed articles, and a confirmed prior document for the changed article | The provider accepts, completes or fails each requested operation | An add commits after `STATE_ACTIVE`. The old document remains available until the replacement is active. An update commits only after the identified old version is retired successfully. An indexing or retirement failure leaves the prior confirmed entry and retains recovery evidence. |
| AC-004 | An interruption during upload, after activation, during retirement or before the manifest commit | The same store and manifest are opened on the next run | The run resumes from verifiable evidence and finishes already successful work without another upload. An unverifiable attempt remains unresolved. Overlap or a manifest write failure preserves the last readable confirmed state. |
| AC-005 | A fixture batch with one new, one changed and one unchanged article | Two successive runs through `main.py` complete using the same manifest | The first run reports one added, one updated, one skipped and zero failed. The second reports zero added, zero updated, three skipped and performs no uploads. Both exit zero. |
| AC-006 | A capped or incomplete scan, a source failure, and fixtures for failed and unresolved provider work | The run exits | The summary reports the scan status and observed outcomes separately. Failed or unresolved work cannot inflate adds or updates. Neither capped nor incomplete discovery removes unseen articles. A failed or unresolved run exits nonzero. |

## Data, success and open decisions

- **Data.** Store scope; source key, canonical URL and current normalized content; confirmed hash and provider document reference; pending attempt, target hash and prior/replacement references; run outcomes. [State and recovery contract](../../kb/contracts/sync-state.md)
- **SC-001 · Offline.** Each P1 scenario passes its independent mocked checks. Capture RED, GREEN and regression evidence, including the no-write second run and interrupted replacement recovery. [Constitution](../../kb/CONSTITUTION.md)
- **SC-002 · Validation.** Show the per-run add, update, skip and failure counts and the confirmed provider outcomes for the one-shot entry point. Daily scheduling and the reviewer-accessible hosted evidence remain deployment work. [Assignment §3](../../docs/assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=4)
- **RISK-001 · Baseline.** It is unverified whether the existing evidence ties exact uploaded bytes to each of the 31 provider documents. The plan must define acceptable evidence and how to resolve entries that cannot be adopted safely. An active status, matching size or source timestamp alone cannot establish a hash. [Feature 02 live evidence](../ai-indexing-assistant/reports/implementation-notes.md#t010--patched-live-answer-and-submission-batch--2026-12-20) · Owner decision.
- **RISK-002 · Replacement and interruption.** Define hash inputs, manifest publication and overlap protection, and how Gemini confirms retirement or reconciles a lost response during planning. If provider status cannot be established, report an unresolved outcome. Live destructive operations require separate authorization. [Provider contract](../../kb/contracts/provider-adapter.md) · [Recovery flow](../../kb/flows/recover-failed-sync.md)
