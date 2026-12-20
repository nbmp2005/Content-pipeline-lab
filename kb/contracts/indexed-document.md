# Indexed document

Version 1. Owned by [knowledge indexing](../modules/knowledge-indexing.md). Use the [normalized article](normalized-article.md) as the identity and citation reference.

| Field | Type and requirement |
| --- | --- |
| Source key and content comparison value | Required article ID and locale plus the exact version submitted |
| Citation metadata | Required title, canonical URL, and source update time. Preserve edit and creation timestamps when available. |
| Store scope and provider references | Required opaque provider store and document/file identifiers or equivalent lookup references. One article can map to multiple provider objects if the chosen strategy requires it. |
| Project status | Required conceptual status: pending, indexed, failed or unknown |
| Provider-reported chunk count | Optional non-negative integer when the provider confirms it |

The adapter maps actual provider responses to these project statuses. An upload accepted for processing may remain pending. Only confirmed indexing supports a successful state transition. For example, an accepted upload awaiting processing has a pending status and a remote reference available for reconciliation. Missing references or ambiguous responses stay pending or unknown until verified. [Adapter contract](provider-adapter.md)
