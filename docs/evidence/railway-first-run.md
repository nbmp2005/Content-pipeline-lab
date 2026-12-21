# Railway first run · Initial indexing

This manually triggered run used an article limit of 3 and the same Gemini File Search Store and persistent Railway volume as the [second run](railway-last-run.md).

| Metric | Result |
| --- | --- |
| Started (UTC) | `2026-12-21T03:00:31.179478+00:00` |
| Finished (UTC) | `2026-12-21T03:01:03.251801+00:00` |
| Duration | 32.07 seconds |
| Discovery | Limited, 1 page |
| Discovered / saved | 3 / 3 |
| Added / updated / skipped | 3 / 0 / 0 |
| Failed / unresolved / not attempted | 0 / 0 / 0 |
| Indexed | 3 |
| Source errors | 0 |
| Provider chunks | Unavailable |
| Exit code | 0 |

## Sanitized execution log

```text
Mounting volume on: [REDACTED]
Starting Container
Run: [REDACTED] | Started: 2026-12-21T03:00:31.179478+00:00
Store: [REDACTED]

Indexing en-us/58353855836307: indexed | [REDACTED]
Indexing en-us/58092679349907: indexed | [REDACTED]
Indexing en-us/57946980891027: indexed | [REDACTED]

Discovery: limited | Pages: 1 | Discovered: 3 | Saved: 3 | Added: 3 | Updated: 0 | Skipped: 0 | Failed: 0 | Unresolved: 0 | Not attempted: 0 | Indexed: 3 | Source errors: 0 | Provider chunks: unavailable | Exit: 0

Finished: 2026-12-21T03:01:03.251801+00:00
```
