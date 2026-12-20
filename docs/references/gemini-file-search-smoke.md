# Gemini File Search smoke test

**2026-12-20 · Blocked on Free Tier.** Gemini File Search Store is the approved provider. API authentication and store creation worked. The test could not verify successful indexing, a grounded answer, or an AI Studio screenshot. The only source uploaded was [`en-us-360051014713.md`](../../data/articles/en-us-360051014713.md), the 10,020-byte [YouTube guide](https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns).

## Live observations

- Python used `python-dotenv` 1.2.4 to read the local `.env` and the official `google-genai` 3.12.0 SDK to call Gemini `v1beta`. `models.list()` authenticated successfully and returned 75 models. Of these, 54 advertised `generateContent`, including `gemini-3.1-flash-lite`, `gemini-3.5-flash-lite`, and `gemini-2.5-flash-lite`. The catalog also listed `gemini-embedding-001`, `gemini-embedding-2`, and `gemini-embedding-2-preview`. Google separately documents which generation models support File Search. [Supported models](https://aistudio.google.com/docs/file-search#supported-models)
- Direct uploads used the unchanged Markdown bytes as `text/plain`, with the article title, ID, and canonical URL supplied as document metadata. Both probes at **800 tokens / 100 overlap** returned HTTP 400. The API gave an upper bound of **512** for `max_tokens_per_chunk`, and the store still listed zero documents after rejection.

| Isolated store | Managed chunk size / overlap | Operation and document result |
| --- | --- | --- |
| `gemini-embedding-2` | 512 / 100 | Upload accepted. The operation returned only its name after 26 polls over 92.78 seconds. A follow-up reported one `STATE_FAILED` document and `failedDocumentsCount=1`. |
| Default `gemini-embedding-001` control | 512 / 100 | Same source and settings. Upload accepted. After 26 polls over 120.59 seconds the operation still returned only its name. The store reported one `STATE_FAILED` document and `failedDocumentsCount=1`. |

Both stores reported 10,020 ingested bytes. In each case the active and pending counter fields were omitted, and the document list confirmed zero active and zero pending documents. The API surfaced no indexing error detail in either operation. The failed indexing cause remains unconfirmed. Local store identifiers and response summaries are in the ignored `.cache/gemini-smoke/` directory.

The exact question **“How do I add a YouTube video?”** was sent once to `gemini-3.1-flash-lite` with the assignment’s verbatim system prompt and the default-model store as the only File Search source. `generate_content` returned **HTTP 403**, classified as billing-related from the provider error. It produced no answer, citations, or usage metadata. The guide’s expected answer is to open **Files/Assets → Apps → YouTube**, paste the video URL, and save the asset. [YouTube guide](https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns)

## Counting and cost

- `STATE_ACTIVE` is the provider’s signal that all chunks for a document are ready. The public store and document resources expose file counts, state, and bytes with no total managed chunk count. For assignment REQ-04, report verified active file counts and label the managed chunk total **unavailable**. Any local estimate or per-query retrieval count needs its own label. `512/100` is a candidate setting accepted by upload validation, with successful indexing still unverified. [Store schema](https://aistudio.google.com/api-reference/file-search/file-search-stores) · [Document schema](https://aistudio.google.com/api-reference/file-search/documents)
- The project was confirmed as Free Tier. No billing was enabled and no paid requests were authorized or made. Google’s public table lists File Search as free on the Free Tier, yet the tested generation request encountered a billing-related 403 on this project. The billing ledger was not inspected. For future budgeting only, the paid indexing list rates are $0.15 per million tokens for Embedding 001 and $0.20 per million text tokens for Embedding 2. Retrieved text contributes to generation input under paid pricing. A corpus cost estimate remains open because indexed token usage was unavailable. [Gemini API pricing](https://aistudio.google.com/docs/pricing#pricing-for-tools) · [File Search pricing](https://aistudio.google.com/docs/file-search#pricing)

## Google AI Studio screenshot

Assignment REQ-05 needs an answer with article URLs visible in Google AI Studio. The official guidance did not establish a native Playground control for attaching an existing API-created store by resource name. Google’s launch demo explicitly requires a paid key. [File Search guide](https://aistudio.google.com/docs/file-search) · [Google’s launch demo](https://blog.google/innovation-and-ai/technology/developers-tools/file-search-gemini-api/)

Once a store has an active document and a grounded query succeeds, a possible route is a private **AI Studio Build preview**. Its server-side Gemini request can use a secret from the same project and pass the existing resource name in `file_search_store_names`. The preview would show the exact question, the answer, and its canonical article link for capture. Whether this preview satisfies REQ-05 and works with the project’s access remains to be confirmed. [AI Studio Build and secrets](https://aistudio.google.com/docs/aistudio-build-mode#api-key-management)
