# Incremental Sync implementation notes

**2026-12-20 · Offline T001–T011 complete.** [TDD evidence](tdd-evidence.md) · [Task checklist](../tasks.md)

- `main.py --sync` validates an explicit store and acquires its manifest lock before discovering articles. It sends only files successfully saved by that invocation through delta classification. The original scrape-only and `--index` paths continue to use their existing behavior.
- The manifest keeps confirmed hashes and pending provider attempts separately. The hash covers the normalized title, canonical URL and body. The attempt ID is durable before upload, the same byte snapshot is used for comparison and upload, and an acknowledged operation name is persisted before polling.
- References and attempt metadata are reconciled before another write. Replacement requires explicit authorization and a verified active target. The previous version must be verified absent before the confirmed entry changes. If provider evidence cannot establish a result, the last confirmed entry and pending evidence are retained. An empty inventory match alone cannot authorize a retry.
- The offline end-to-end fixture reported `Added: 1 | Updated: 1 | Skipped: 1 | Failed: 0` and exited zero. Repeating the same fixture reported `Added: 0 | Updated: 0 | Skipped: 3 | Failed: 0`, with zero uploads or retirements and exit zero.

The 31 submission documents were left untouched. Their hash baseline remains unverified. The operating boundary is one shared local state directory per store, with OS-managed locks on Windows and POSIX. The actual provider retirement behavior, live quota handling for sync and any baseline adoption remain subject to separately authorized T012 evidence. The AI Studio screenshot is still outstanding.

## T012 · Isolated live sync and unchanged rerun · 2026-12-20

**Outcome** Passed the authorized two-run validation. Used a new Gemini test store, the existing Free Tier key from local `.env`, and one fresh persistent state directory for both runs. The local verification wrapper invoked the normal CLI entry point with the arguments below. It guarded retirement on both runs and preemptively blocked uploads on the second run if the CLI tried to submit one.

```powershell
python main.py --sync --article-limit 3 --state-dir .cache/gemini-smoke/t012-sync-20261220-214616-199984/state --output-dir .cache/gemini-smoke/t012-sync-20261220-214616-199984/articles
```

| Check | Initial sync | Unchanged rerun |
| --- | --- | --- |
| Discovery and saves | Limited, one page, 3 discovered and saved | Limited, one page, 3 discovered and saved |
| Added / updated / skipped | 3 / 0 / 0 | 0 / 0 / 3 |
| Failed / unresolved / not attempted | 0 / 0 / 0 | 0 / 0 / 0 |
| Upload calls / retirement calls | 3 / 0 | 0 / 0 |
| Newly indexed / active in store | 3 / 3 | 0 / 3 |
| Confirmed / pending manifest entries | 3 / 0 | 3 / 0 |
| Elapsed / CLI exit | 43.20 seconds / `0` | 8.91 seconds / `0` |

Read-only Gemini inventories after both runs listed exactly three `STATE_ACTIVE` documents. Each source key and document name matched the manifest. Each persisted `sha256-markdown-v1` content hash also matched its saved Markdown file. The manifest bytes were identical across runs. Gemini chunk counts remained `unavailable`, and the wrapper took **55.12 seconds** including store setup and inventory checks. It exited `0` with no quota or provider errors.

The raw CLI logs, provider resource names, manifest and count reconciliation are under the ignored local `.cache/gemini-smoke/t012-sync-20261220-214616-199984/` directory. The 31 submission documents were untouched. Live replacement and deletion remain outside this validation, billing settings were unchanged, and the AI Studio screenshot remains outstanding.
