# Docker & Deployment data model

| Entity | Identity and lifecycle |
| --- | --- |
| Runtime configuration | One environment-injected credential and explicit Gemini store resource name per deployment. Credentials are never persisted in run evidence. |
| Store and volume pair | Full Gemini resource name paired with the manifest in `/data/state`. The manifest identifies confirmed versions and pending attempts. The volume keeps the same files across invocations. |
| Article and document | Existing locale and article ID tie Markdown in `/data/articles` to scoped Gemini document references. Gemini owns chunking. A missing provider chunk count stays unavailable. |
| Cron run | Run ID, UTC start and finish, scope, discovery, counts and exit status. Private logs go to stdout and stderr for Railway to capture. |
| Public artifact | Sanitized snapshot of a real Railway run, updated after review. The README links to the latest published snapshot. |

The [existing manifest](../incremental-sync/contracts/sync-manifest.md) and [run report](../../kb/contracts/run-report.md) retain their formats and lifecycle. [Deployment contract](contracts/deployment-runtime.md)
