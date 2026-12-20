# Sync state

Version 1. Owned by [incremental sync](../modules/incremental-sync.md). Storage format and atomic update mechanism remain open.

| Record | Required contents |
| --- | --- |
| Scope | Store and environment identity sufficient to keep development and submission state separate |
| Confirmed entry | Source key, content comparison value, and confirmed [indexed-document](indexed-document.md) references for the last successful version |
| Pending operation | Source key and target comparison value, plus available operation identity or remote references and the recovery phase |
| Prior version references | Present when replacing an existing article and needed for recovery, verification or approved cleanup |

A source key has at most one confirmed current version per store scope. Do not commit a new version until the corresponding remote operation reaches the required indexing status and the approved replacement steps succeed. Store enough pending evidence to reconcile retries. Recoverable storage failure leaves an unresolved operation for the next run. Unclear remote outcomes block blind re-upload.

Example: version A remains confirmed while version B is pending. Following a restart, reconcile B before retrying and commit B only after successful indexing and replacement. An absent article in a capped or failed scan supplies no removal authorization. [Recovery](../flows/recover-failed-sync.md)
