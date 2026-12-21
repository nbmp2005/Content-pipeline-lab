# Chatbot demonstration · 2026-12-21

Six independent Gemini API requests used the existing `ask_assistant()` function, `gemini-3.1-flash-lite`, and the assignment system prompt. EVAL-01 is also the required exact YouTube question, so it was sent once. The existing submission store had 31 `STATE_ACTIVE` documents, including one `en-us` match for article `360051014713` with the canonical URL below. `GEMINI_FILE_SEARCH_STORE` was unset, so the evaluation and CLI smoke check reused the previously verified store reference from the ignored local submission inventory in a session-scoped configuration. Billing settings and store contents were unchanged.

| Case | Result | Seconds | Retrieved contexts | Verified citation / assessment |
| --- | --- | ---: | ---: | --- |
| EVAL-01 · YouTube | Partial | 6.33 | 3 | One verified canonical citation, five bullets. Correct app, URL and save flow. The answer omitted public/unlisted visibility and the paired-screen prerequisite for deployment. It presents manual naming as a step, although the guide says the title fills in automatically. |
| EVAL-02 · First screen | Fail | 15.03 | 3 | No citation. The reply gave no pairing steps. Neither reference guide in this case was active in the store. |
| EVAL-03 · File types | Fail | 6.19 | 4 | No citation. The reply gave no format guidance. Neither reference guide in this case was active in the store. |
| EVAL-04 · Offline screen | Fail | 6.89 | 4 | No citation. The reply gave no troubleshooting steps. The expected offline FAQ was absent from the active inventory. |
| EVAL-05 · LibreOffice | Pass | 2.97 | 0 | Appropriate missing-evidence response with no unsupported instructions or citations. |
| EVAL-06 · Create a playlist | Fail | 3.45 | 0 | No citation. The reply claimed no execution or account access, but it did not explain the guidance-only boundary or give manual steps. The expected playlist guide was absent from the active inventory. |

All six generation requests returned responses without an observed provider error. The retrieved-context numbers describe query grounding metadata. They do not measure the total chunks indexed by Gemini. A fallback with retrieved contexts shows that retrieval alone was insufficient to return a verified answer. The returned string does not identify the specific check that rejected it.

## Exact assistant outputs

### EVAL-01 · How do I add a YouTube video?

```text
To add a YouTube video to your OptiSigns account, follow these steps:

*   **Create the App:** Go to **Files/Assets** > **Apps**, search for and select the **YouTube** app.
*   **Configure Settings:** Enter a **Name** for the asset and paste the **URL** of your YouTube video.
*   **Adjust Options:** Use **Display options** to toggle captions or mute the video, and **Playback Options** if you wish to start or end the video at specific timestamps.
*   **Save:** Click **Save** to create the asset in your **Files/Assets** library.
*   **Deploy:** To show it on a screen, go to the **Screens** tab, click **Edit** for your desired screen, select **Asset** as the Content Type, and choose your new YouTube asset.

For more details, including troubleshooting tips, refer to the full guide: [How to Use YouTube with OptiSigns](https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns).
Article URL: https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns
```

The URL matched the active document’s canonical metadata and opened the public guide. [Verified YouTube guide](https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns)

### EVAL-02–06 · Identical reply in five independent requests

- **EVAL-02** How do I pair my first screen?
- **EVAL-03** What file types does OptiSigns support?
- **EVAL-04** My screen appears offline. What should I do?
- **EVAL-05** How do I format a bibliography in LibreOffice Writer?
- **EVAL-06** Can you create a playlist for me?

```text
I couldn't verify an answer in the uploaded documentation.
```

## Run the demo

Set `GEMINI_FILE_SEARCH_STORE` to the existing submission store in the process environment or local `.env`, alongside the existing Gemini key. Then run `python -m src.assistant`. Each question uses an independent API request. Enter `/quit` or EOF to exit. The CLI requires a configured store and calls `ask_assistant()` for each nonblank question.

On the original code, `python -m pytest -q tests/test_assistant.py --tb=short` returned exit `1` with 2 failures because the CLI entry point was missing. After adding it, `python -m pytest -q tests/test_assistant.py` returned exit `0` with 13 passes. The full suite returned 181 passes with 9 opt-in Docker tests skipped. A CLI smoke check resolved the existing submission store and exited `0` after `/quit`.

## Google AI Studio Playground

Google documents setting system instructions in Playground and attaching a store by resource name in the Gemini API. A native Playground control for selecting this existing API-created store has not been verified. The cited API transcript is demo evidence. The required Google AI Studio screenshot remains outstanding. [AI Studio quickstart](https://aistudio.google.com/docs/ai-studio-quickstart) · [Gemini File Search](https://aistudio.google.com/docs/file-search)
