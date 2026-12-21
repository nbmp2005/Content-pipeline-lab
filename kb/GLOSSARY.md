# Glossary

| Term | Meaning in this project |
| --- | --- |
| Article ID and locale | Zendesk's source article identifier and language variant. Together they identify a source article. The supported public locale is `en-us`. |
| Canonical URL | Public Help Center URL for the article. The verified source field is `html_url`. |
| HTML and Markdown normalization | Conversion of source HTML into consistent Markdown with meaningful headings, lists, links, tables and code. |
| REST API and cursor pagination | The public HTTP article interface and the process of following the returned cursor links until the response marks the last page. |
| Chunk and embedding | A piece of a document indexed for retrieval and its numeric representation when the provider uses embeddings. Count local chunks separately from provider-reported chunks. |
| Vector store and file search | The selected provider's document index and retrieval capability. |
| Retrieval and citation | Finding relevant indexed content and linking the relevant source article using the prompt's `Article URL:` line. |
| Content hash | Digest of a deterministic representation used to detect a change. Sync uses SHA-256 over a deterministic JSON array of title, canonical URL, and Markdown body. |
| Idempotency and delta sync | Safe repeated processing of the same state and a repeatable comparison that uploads only eligible new or changed articles. |
| Indexing status | Evidence that an accepted upload has become available for retrieval or has failed. Gemini `STATE_ACTIVE` confirms availability. Failed and pending documents do not count as indexed. |
| Manifest and watermark | A manifest stores article versions and provider mappings. A watermark marks a time-based progress boundary. The approved public scan uses content comparison. |
| TDD and acceptance criteria | Test-driven development using Red, Green and Refactor. Acceptance criteria describe the observable conditions a feature must satisfy. |
| ADR and UI | Architecture decision record and user interface. |
| One-shot job | A batch execution that runs once, produces an outcome and exits. The cloud scheduler starts a new execution each day. |
