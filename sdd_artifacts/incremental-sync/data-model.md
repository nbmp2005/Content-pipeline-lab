# Incremental Sync data model

| Entity | Identity and data | Lifecycle |
| --- | --- | --- |
| Source article and normalized document | Locale and article ID form the key. Current content consists of title, canonical URL and normalized Markdown body. The full saved file retains original metadata. | Existing public listing and Markdown save behavior. Only a successful current-run save is eligible to compare or upload. |
| Provider document | Full store and document names, source metadata, optional attempt ID, observed provider state. | New target must become active. An update may temporarily have two active documents. Retire only the recorded prior version after authorization and verification. |
| Manifest | Schema version, hash scheme, full store name, confirmed map and pending map. | Load and validate under a run lock. Atomically publish each transition. Unseen entries remain intact. |
| Confirmed entry | Source key, content hash, confirmed document name. | Seed only with verified upload provenance, or commit after successful provider operations. Replacements atomically supersede the previous confirmed entry. |
| Pending attempt | Source key, target hash, attempt ID, phase, and optional operation, prior and replacement references. | Record before the external write and retain until a verified commit or known safe failure. Reconcile before another upload. |
| Run outcome | Scan status, selected scope, discovered and terminal article counts, confirmed indexed count, timings and diagnostics. | Emitted per run. No local chunk model or durable run-log database. Provider chunk count remains optional. |

Version and recovery invariants are defined in the [manifest contract](contracts/sync-manifest.md). Host placement and log retention are deployment decisions.
