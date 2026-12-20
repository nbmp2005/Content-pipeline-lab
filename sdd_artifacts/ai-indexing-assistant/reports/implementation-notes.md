# Feature 02 live validation

## T010 · Free Tier smoke · 2026-12-20

**Outcome** Blocked. The approved isolated run used one article within the three-article maximum so it could stop after the first indexing failure. A process-local blank `GEMINI_FILE_SEARCH_STORE` selected a new store. The run used the existing Free Tier credentials and a fresh ignored output directory.

```powershell
.\.venv\Scripts\python.exe main.py --index --article-limit 1 --output-dir .cache\gemini-smoke\t010-20261220-203321-343\articles
```

| Check | Observed result |
| --- | --- |
| Discovery | `limited`, one source page, one article selected |
| Fresh Markdown | One file, `en-us-58353855836307.md` (8,163 bytes), with matching ID, locale and canonical URL |
| Source and save failures | 0 source errors, 0 article processing failures |
| Provider | New store created, upload produced operation and document references, and document status was `STATE_FAILED` |
| Indexing counts | 0 indexed, 1 failed, 0 unresolved, 0 not attempted |
| Provider chunk count | `unavailable` |
| Exit and elapsed time | Process exit `1`, CLI summary `Exit: 1`, 114.28 seconds |

The verification stage emitted the exact sanitized error **`Gemini reported STATE_FAILED for the document.`** No HTTP 403 or provider reason code appeared in this run. The batch confirms the earlier indexing failure persists. This run did not exercise generation. Provider identifiers and the original CLI output remain in the ignored local `.cache/gemini-smoke/t010-20261220-203321-343/run.log`.

Stopped after this run. No billing changes, further API checks, larger batches, or AI Studio screenshot. T010 remains open because live indexing and the screenshot requirement are unsatisfied. [T010 task](../tasks.md) · [Prior smoke evidence](../../../docs/references/gemini-file-search-smoke.md)

## T010 · Updated Free Tier project · 2026-12-20

**Outcome** Indexing passed. The exact YouTube question ran against the same store, but the assistant returned its verification fallback and produced no citation. T010 live acceptance remains open.

The run loaded the key from the updated local `.env`, created a fresh isolated store, and submitted only the existing `data/articles/en-us-360051014713.md` (10,020 bytes). It used the existing `load_gemini_config`, `open_gemini_client`, `resolve_store`, and `upload_document` functions. This targeted run did not invoke `main.py` or rescrape, so the YouTube guide was the only article in scope. The uploader used the existing `gemini-embedding-001` store configuration and managed 512/100 chunking.

| Check | Observed result |
| --- | --- |
| Indexing state | `STATE_ACTIVE` confirmed by the existing uploader |
| Document counts | 1 submitted, 1 indexed, 0 failed, 0 unresolved, 0 not attempted |
| Provider chunk count | `unavailable` |
| Elapsed time | 15.50 s through indexing, 5.44 s for the assistant check, 20.94 s total |
| Exit status | `1` for the combined smoke and answer verification. Indexing succeeded. |

After indexing passed, `ask_assistant` sent **“How do I add a YouTube video?”** to `gemini-3.1-flash-lite` with the exact assignment prompt and File Search restricted to the same store. The exact sanitized result was **“I couldn't verify an answer in the uploaded documentation.”** The result contained neither procedural guidance nor a canonical `Article URL:` citation. The helper exposes the same fallback for provider request errors and insufficient or ambiguous grounding, so this result does not identify which condition occurred. The ignored local evidence is at `.cache/gemini-smoke/t010-new-key-20261220-205440-028908/result.json`.

Stopped after one upload and one assistant check. No billing changes, full-corpus upload, follow-up requests, or AI Studio screenshot. [T010 task](../tasks.md)

## T010 · Existing store generation diagnostic · 2026-12-20

**Outcome** Gemini generated an answer with an inline citation to the active YouTube guide. The helper rejected the citation format. A local fix passed replay of the captured response. Google AI Studio screenshot acceptance remains open.

- Reused the isolated store and confirmed it listed exactly one document in `STATE_ACTIVE`. Its display name was `en-us-360051014713.md`, the article ID was `360051014713`, and its `article_url` metadata matched the [canonical guide](https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns).
- Sent one `gemini-3.1-flash-lite` `generate_content` request with the exact assignment system prompt, **“How do I add a YouTube video?”**, and File Search restricted to the existing store. It returned in **4.17 seconds** with no provider error code or message. The diagnostic process exited `0`.
- The original answer gave five steps covering Files/Assets → Apps → YouTube, pasting the video URL, optional display and playback settings, and saving. Its final paragraph linked the guide using Markdown. The guide says the asset name fills in automatically, while the generated answer described entering it as a step. The core setup steps match the guide.
- The response included three retrieved contexts and six grounding supports. All three contexts matched the active document by display name. The contexts exposed title, text, custom metadata and store reference, with no URI or document-name field. The first context contained the canonical URL. These are retrieved context counts, separate from the store's managed chunk count.
- Replaying the raw response through the original `ask_assistant` reached the citation guard. The parser found zero literal `Article URL:` lines even though the inline Markdown link exactly matched the verified canonical URL. The fix recognizes grounded inline Help Center links and emits the prescribed citation lines when Gemini leaves them out. Unverified links still trigger the fallback.

The original answer text, complete grounding metadata and document identity are in the ignored local `.cache/gemini-smoke/t010-new-key-20261220-205440-028908/generation-diagnostic.json`. The same response replayed offline through the patched helper preserved the five steps and appended one verified `Article URL:` line. The focused suite had **2 expected RED failures**, then **11 passed**. The full offline suite had **114 passed**. [TDD evidence](tdd-evidence.md#t010--inline-citation-verification)

Stopped after the one generation request. No new store, uploads, billing changes, second generation request, or AI Studio screenshot.

## T010 · Patched live answer and submission batch · 2026-12-20

The patched assistant asked **“How do I add a YouTube video?”** once against the existing active guide in **4.61 seconds**. It returned five steps covering the YouTube app, pasting the video link, saving, and optional deployment. The output included a verified `Article URL:` line for the [canonical YouTube guide](https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns), and the check exited `0`. The generated steps again described entering a name, which the guide says is filled automatically. The original response is in the ignored local `.cache/gemini-smoke/t010-new-key-20261220-205440-028908/patched-live-answer.json`.

The submission batch reused the store that already contained the active guide. Before the batch, the pipeline's existing authorization stop rule was extended to provider quota (`429`) and service-unavailable (`503`) errors. The uploader also stops polling on those responses, preserves the status and keeps an unconfirmed write unresolved. Focused offline checks reproduced the extra requests before the change. Both four-case focused checks passed afterward, and the full offline suite passed **121 tests**.

```powershell
.\.venv\Scripts\python.exe main.py --index --article-limit 30 --output-dir .cache\gemini-smoke\t010-submission-20261220-210309-020\articles
```

| Check | Observed result |
| --- | --- |
| Discovery and Markdown | `limited`, one source page, 30 selected, 30 distinct fresh files (401,302 bytes), 0 source and article processing failures |
| Batch indexing | 30 indexed, 0 failed, 0 unresolved, 0 not attempted |
| Store inventory | 31 `STATE_ACTIVE` documents with 31 distinct article IDs, including the exact pre-existing YouTube document. All 30 new documents matched the fresh Markdown by ID, locale, canonical URL and update time. |
| Store bytes and chunks | 411,322 raw bytes. Gemini reported 31 active documents and omitted the failed and pending counters. The document list contained no failed or pending entries. Managed chunk count was `unavailable`. |
| Exit and duration | CLI exit `0` in 399.15 seconds. Read-only inventory verification exited `0`. |

The inventory's first read with an explicit page size of 50 returned HTTP 400. The read with SDK default pagination succeeded. The batch made no retries of article uploads and reported no provider-wide errors. Billing settings were unchanged. CLI output, process summary, store resource name and the verified inventory are kept locally in the ignored `.cache/gemini-smoke/t010-submission-20261220-210309-020/` directory.

### Google AI Studio screenshot

Open Playground in AI Studio under the project that owns the submission store. Select Gemini 3.1 Flash-Lite if available, then open **Run settings → System Instructions** and paste the [exact assignment prompt](../../../docs/business/scope-and-requirements.md#prescribed-system-prompt). The official quickstart documents those controls. Browser inspection reached the AI Studio welcome page but could not verify the Playground's store controls. The official File Search guide documents selecting a resource with `file_search_store_names` via the API. [AI Studio quickstart](https://aistudio.google.com/docs/ai-studio-quickstart) · [File Search guide](https://aistudio.google.com/docs/file-search)

If the Playground exposes a **File Search** tool with an existing-store picker, select the submission resource name printed by the batch and recorded under `store` in the local `inventory.json`. Ask exactly **“How do I add a YouTube video?”** and capture the question, the answer and the visible canonical article URL in one screenshot. Save it as `ai-studio-youtube.png` in this report directory once verified. If the picker is absent, direct attachment remains blocked. Manual upload would create different evidence, and the API answer does not supply the required UI screenshot. T010 remains open for that evidence.
