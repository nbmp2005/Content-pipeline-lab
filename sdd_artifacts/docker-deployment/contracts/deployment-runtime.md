# Deployment runtime contract

**Owner** `main.py` and `src/incremental_sync.py` · **Version** 1 proposed.

| Input or output | Contract |
| --- | --- |
| Credential | One nonempty runtime environment string, `GEMINI_API_KEY` or `API_KEY`. Prefer the Gemini-specific name when both runtime values are set. Local dotenv fallback uses the same name order and follows all process values. |
| Store | `GEMINI_FILE_SEARCH_STORE` is a required full store resource name for deployment sync. |
| Persistence | Mounted, writable `/data`, with manifest under `/data/state` and Markdown under `/data/articles`. Paths must resolve within the mount. |
| Invocation | Default `python -u main.py --sync --deployment --state-dir /data/state --output-dir /data/articles`. Optional `--article-limit` is a positive integer. Retirement stays gated by `--allow-replacement`. |
| Result | Existing run-summary fields and application exit code. Invalid volume or pairing yields nonzero before upload or retirement. Runtime errors use sanitized diagnostics. |

The pairing check reuses the complete inventory and existing manifest lock. Each remote document must match a confirmed reference or a unique pending attempt for its source key. A missing confirmed reference requires a consistent recorded retirement transition. An empty inventory with an empty manifest is the new-store case. A populated inventory with empty state is rejected.

**Public evidence example shape** `Started: <UTC> | Finished: <UTC> | Added: <n> | Updated: <n> | Skipped: <n> | Failed: <n> | Unresolved: <n> | Exit: <code>`. Publish only observed values, with discovery, run ID, indexed count and the sanitized outcome. Omit credentials, private resource references and raw traces. [Run-report contract](../../../kb/contracts/run-report.md)
