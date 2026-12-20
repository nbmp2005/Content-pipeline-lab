# Source ingestion

**Responsibility (REQ-02, REQ-07).** Discover public `en-us` articles using anonymous Zendesk REST cursor pagination. Private data and privileged exports are outside this module.

**Interface.** Take the Help Center base URL, locale and optional article limit. Emit validated [source articles](../contracts/source-article.md) and discovery progress. Proposed location is under `src/`. The HTTP client is a [technical choice](../ADR/README.md).

**Invariants and recovery.** Follow the returned next links to completion unless the requested limit is reached. Count unique article keys. Detect malformed data, repeated cursors and source failures. Handle documented throttling and transient errors with bounded retry. Expose partial discovery as such.

**Evidence and tests.** Log pages read, unique discoveries and failures. Mock multi-page and capped reads, duplicate IDs, empty bodies, missing fields, repeated cursors, timeouts and rate limiting. [Survey evidence](../../docs/business/source-analysis.md#public-english-corpus-survey) · [Initial load](../flows/initial-ingestion.md) · [Daily sync](../flows/daily-delta-sync.md)
