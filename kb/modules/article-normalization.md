# Article normalization

**Responsibility (REQ-02).** Convert the article body from HTML to clean Markdown. Keep meaningful content and link semantics. Remove clearly irrelevant navigation, ads and repeated chrome.

**Interface.** Convert a [source article](../contracts/source-article.md) to a [normalized article](../contracts/normalized-article.md) or an explicit failure. Preserve identity, title, canonical URL and source timestamps. The pipeline writes Markdown under `data/articles/`. Proposed conversion location is under `src/`. [Tooling candidates](../ADR/README.md)

**Invariants and recovery.** Equivalent input should yield deterministic comparison data. Preserve headings, lists, tables, code and relative links. Article HTML is untrusted input. Report empty usable output or invalid metadata with the source key and reason.

**Evidence and tests.** Use offline HTML fixtures with structure, relative links, chrome, malformed markup and blank bodies. Verify Markdown and metadata observable at the boundary. [Initial load](../flows/initial-ingestion.md) · [Daily sync](../flows/daily-delta-sync.md)
