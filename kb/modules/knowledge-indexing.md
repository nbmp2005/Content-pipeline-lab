# Knowledge indexing

**Responsibility (REQ-04, REQ-07).** Upload Markdown through the selected provider API. Observe indexing completion and support the approved replacement lifecycle. Corpus-wide index coverage and chunk ownership depend on [technical validation](../ADR/README.md).

**Interface.** Submit [normalized articles](../contracts/normalized-article.md) through the [provider adapter](../contracts/provider-adapter.md). Return [indexed-document](../contracts/indexed-document.md) status, source provenance, known provider references and available file/chunk measurements. Proposed location is under `src/`.

**Invariants and recovery.** Keep source identity and citation URL associated with indexed content. Distinguish file acceptance from indexing success. Reconcile timeouts and pending operations before retrying. Follow the approved replacement and deletion policy.

**Evidence and tests.** Log confirmed files indexed and separate local and provider chunk counts. Mock pending, successful, failed and uncertain provider outcomes and verify retention of citation metadata. [Initial load](../flows/initial-ingestion.md) · [Recovery](../flows/recover-failed-sync.md)
