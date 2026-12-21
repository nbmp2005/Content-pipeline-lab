# Railway full-corpus execution and later inventory

## Historical full execution

The project owner supplied these execution counts. The raw logs, exact UTC timestamps, and duration were unavailable for this run. This entry records the failed execution as reported.

| Metric | Reported value |
| --- | ---: |
| Discovered | 399 |
| Saved | 399 |
| Newly indexed | 393 |
| Skipped | 3 |
| Failed | 3 |
| Exit code | 1 |

## Later read-only Gemini inventory

A later API inventory of the deployment store returned 399 active documents, 0 failed, and 0 pending. It included active English YouTube guide `360051014713`. This snapshot describes the store at the time of the inventory check. The full execution above still has exit code 1. An exact provider-managed chunk count was unavailable.

The [first capped run](railway-first-run.md) and the [unchanged capped rerun](railway-last-run.md) retain their original excerpts. No successful automatic cron execution or live document replacement has been evidenced.
