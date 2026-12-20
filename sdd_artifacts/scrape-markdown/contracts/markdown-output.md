# Markdown output contract

**Version:** 1, planned · **Owner:** [Article normalization](../../../kb/modules/article-normalization.md)

One file per successful source key at `<output-dir>/en-us-<article-id>.md`. The default directory is `data/articles/`. The document starts with a fixed metadata block, then a blank line and non-empty Markdown body. Emit required lines in the example order. `Title` is a JSON-quoted string to preserve special characters without injecting extra metadata lines. Optional timestamp and section lines appear in order as `Edited at`, `Created at`, `Section ID`, when supplied. Keep timestamp strings as returned. The literal `Article URL:` line carries the canonical public URL.

Synthetic example for `en-us-101.md`:

```markdown
Title: "Pair a screen"
Article ID: 101
Locale: en-us
Article URL: https://support.optisigns.com/hc/en-us/articles/101
Updated at: 2026-01-01T00:00:00Z

## Pair

Enter the pairing code. [Go to the original section](https://support.optisigns.com/hc/en-us/articles/101#pair)
```

Use UTF-8 without a byte-order mark, LF newlines and one final newline. Keep fixed converter options and avoid global whitespace collapsing or trimming inside code blocks. Preserve useful relative and fragment link destinations by resolving them against the article URL. The metadata and article body are separable so later comparison can exclude timestamp-only changes. No digest is calculated in this feature. [Normalized article contract](../../../kb/contracts/normalized-article.md)

Missing required metadata or unusable content fails normalization. A write or replacement failure is reported per article and cannot count as a save. Preserve any previous valid target on failure and publish new content only after the temporary output was fully written.
