# Scrape & Markdown implementation notes

## Group 2 — T004–T005 (2026-12-20)

- [`normalize_article(article)`](../../../src/article_normalization.py) parses and cleans the source HTML and returns Markdown text. It preserves source metadata in the fixed header, including the visible `Article URL:` line. It raises `NormalizationError` for missing required data, unusable content or a supported parser/converter failure.
- `save_markdown(article, markdown, output_dir)` publishes the text separately. It expects an existing output directory and returns the saved path. The filename is based on locale and article ID. A same-directory temporary write precedes replacement. File-system failures propagate as `OSError` subclasses, so the future batch can report publication failures independently. A failed replacement keeps the previous file.
- Relative links and article fragments resolve against the source URL. Safe embedded video URLs remain as ordinary links, and the active frame is removed. The converter escapes literal table pipes and sizes the code fence around literal backticks without stripping significant code whitespace.
- The [representative fixture](../../../tests/fixtures/article-content.html) and [offline tests](../../../tests/test_article_normalization.py) cover the output contract and independent failure paths. The [TDD evidence](tdd-evidence.md) records 16 focused and 60 combined passing tests. CLI integration and live submission checks remain pending.

## Group 3 offline slice — T006–T008 (2026-12-20)

- [`main.py`](../../../main.py) validates a positive optional limit and prepares and checks the output directory. It then uses one HTTPX client to walk the listing and pass selected articles to the existing normalization and publication functions.
- The per-article callback catches `NormalizationError` and file `OSError` in separate blocks. It reports the stage, article key and reason, then lets discovery continue. The saved count increments only after successful publication.
- The final summary reports `Discovery` (`complete`, `limited`, or `incomplete`), `Pages`, `Selected`, `Saved`, `Failed`, `Source errors` and `Exit`. `Failed` counts article failures at validation, normalization or write stages. A source-page failure is counted separately. Validation precedes selection, so article failures cannot be inferred from `selected - saved`.
- Exit 0 means a complete or intentionally limited run without errors. Exit 1 covers a failed or partial run, including an unusable destination before discovery. Invalid CLI input exits 2 before any request. A later source failure keeps files already saved.
- [Mocked batch tests](../../../tests/test_scrape_markdown.py) passed 9 cases. The [full offline TDD record](tdd-evidence.md) reports 69 passing tests. T009 remains **NOT RUN**. No new dependencies or changes to the source and normalization modules were needed.

## T009 — Live acceptance and full English corpus (2026-12-20)

Group 3 was approved before this run. The user authorized anonymous GET requests to the public OptiSigns Help Center. The runs below used the existing CLI on Python 3.12.16. No application changes were needed.

| Command from the repository root | Discovery | Pages | Selected | Saved this run | Article failures | Source errors | Exit | Elapsed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `.\.venv\Scripts\python.exe -m pytest -q` | 69 offline tests passed | — | — | — | — | — | 0 | 1.63 s |
| `.\.venv\Scripts\python.exe main.py --article-limit 3 --output-dir data/articles-smoke` | limited | 1 | 3 | 3 | 0 | 0 | 0 | 2.89 s |
| `.\.venv\Scripts\python.exe main.py --article-limit 35 --output-dir data/articles-submission` | limited | 1 | 35 | 35 | 0 | 0 | 0 | 4.19 s |
| `.\.venv\Scripts\python.exe main.py` | complete | 4 | 399 | 399 | 0 | 0 | 0 | 15.79 s |

The smoke and submission directories did not exist before their runs. The full output directory contained only `.gitkeep` and zero Markdown files before the uncapped run. Counted only newly saved files. An offline file scan with the virtual environment Python independently verified all 3, 35, and 399 records, including UTF-8 and LF, required metadata and optional-field order, source timestamps, canonical URL identity, stable unique filenames, non-empty article bodies, and absence of leftover temporary files. The fresh submission run exceeds the 30-file minimum in SC-001.

The full corpus contains 2,875,125 Markdown bytes. The structure scan found 383 files with headings, 208 with Markdown tables, 40 with fenced code, 394 with HTTPS Markdown links, and 202 with links to a Help Center article fragment. Articles do not all contain each structure.

### Representative source comparison

A separate read-only check used the virtual environment Python and HTTPX to GET `https://support.optisigns.com/api/v2/help_center/en-us/articles/<id>.json` for the four articles below. Each returned HTTP 200. Each file's metadata matched the source exactly, and a second conversion of the fetched record matched the saved bytes.

| File | Fidelity check |
| --- | --- |
| [YouTube guide](../../../data/articles/en-us-360051014713.md) | Confirmed the required guide title, canonical URL, setup headings, and all seven source-fragment link targets. |
| [Getting Started Guide](../../../data/articles/en-us-18823504383891.md) | Verified the heading hierarchy and meaningful Markdown table content, including the lowercase pairing-code tip. |
| [Offline screen guidance](../../../data/articles/en-us-360016484473.md) | Verified the troubleshooting text and all five related-article link destinations. |
| [Microsoft Teams Rooms guide](../../../data/articles/en-us-52350277262483.md) | Verified its source preformatted block content was retained in the Markdown. |

**Outcome.** T009 passed. There were no article, source, or file-verification failures. An initial shell preflight command used unsupported PowerShell syntax and was rerun successfully before live execution. No code or dependencies changed. AI indexing was not started.
