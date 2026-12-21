# Docker & Deployment requirements checklist

**Status** Specification checks passed. Awaiting owner approval. Live acceptance remains pending.

- [x] **Source and traceability.** The [requirements table](../spec.md#requirements-and-traceability) maps each requirement to the assignment, KB or owner direction.
- [x] **Completeness.** Container packaging, credential aliases, `/data`, store pairing, daily Railway execution, logs and public evidence have acceptance criteria.
- [x] **Clarity and testability.** The three P1 scenarios have independent checks. The [acceptance table](../spec.md#acceptance-criteria) distinguishes fixture results from live Railway evidence.
- [x] **Scope.** One container instance, no web server and no additional scheduler. The existing CLI modes and separate screenshot obligation are preserved.
- [x] **Edge cases.** Nonzero exits, missing credentials, bad persistence, wrong store scope, empty state against a populated store and overlapping triggers are covered.
- [x] **Measurable success.** A second container must confirm persistence and zero unchanged uploads. A reviewer must be able to open the real run artifact signed out.
- [x] **Exact prompt.** The [scope](../spec.md#outcome-and-scope) links the original prompt unchanged.
- [x] **KB alignment.** One-shot execution, protected credentials, durable state and observable outcomes follow the [scheduling module](../../../kb/modules/scheduling-observability.md) and [run-report contract](../../../kb/contracts/run-report.md).
