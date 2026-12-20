# Normalized article

Version 1. Owned by [article normalization](../modules/article-normalization.md). Each accepted [source article](source-article.md) produces one Markdown article and associated metadata.

| Field | Type and requirement |
| --- | --- |
| Source key | Required pair of article ID and locale |
| Title and canonical URL | Required strings copied from source |
| Source timestamps | Required source update timestamp. Retain edit and creation timestamps when present. |
| Markdown | Required non-empty UTF-8 document |
| Content comparison value | Required deterministic digest or comparable representation of the normalized content and citation-bearing metadata |
| Section ID | Optional source integer |

Preserve meaningful headings, lists, links, tables and code blocks. Relative link targets must retain their meaning against the source article and fragments must remain usable. Remove irrelevant page chrome. Timestamps describe provenance. A timestamp-only change is insufficient evidence of a content change. Confirm the canonical serialization and digest choice during [technical validation](../ADR/README.md).

For example, a video guide's Markdown retains its heading and setup list alongside its original article URL. Output that loses required metadata or has no usable Markdown is a normalization failure and is ineligible for upload.
