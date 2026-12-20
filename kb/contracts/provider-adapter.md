# Provider adapter

Version 1 conceptual boundary for one selected AI provider. Provider-specific endpoints, SDK signatures, status mappings and file limits require technical validation. [Decision index](../ADR/README.md)

| Operation | Contract |
| --- | --- |
| Submit article for indexing | Takes a [normalized article](normalized-article.md) or derived documents with source metadata plus a target store. Returns a known operation reference or an explicit uncertain result. |
| Check or reconcile | Uses available references or an approved lookup mechanism to return [indexed-document](indexed-document.md) status without assuming upload completion. |
| Replace or retire a prior version | Uses confirmed target and prior references under the approved lifecycle policy. Destructive remote operations require explicit authorization. |
| Retrieve evidence | The configured assistant's provider retrieval returns relevant indexed content with recoverable source provenance. This is a capability boundary, not a requirement for a separate query service. |

Treat throttling, temporary service failures and ambiguous timeouts as recoverable only within the approved retry and reconciliation policy. Distinguish permanent input/configuration errors. Example: a submit timeout after provider receipt produces an uncertain result, which the job reconciles before another write. Status and count fields describe project evidence rather than assumed provider payload fields.
