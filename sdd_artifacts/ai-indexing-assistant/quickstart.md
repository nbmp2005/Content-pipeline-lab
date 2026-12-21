# AI indexing and assistant quickstart

These commands use the implemented pipeline. Use Python 3.12 with the repo virtual environment activated. Install the implementation dependencies and test runner with `python -m pip install -r requirements-dev.txt`.

Set `GEMINI_API_KEY` in the process environment or the repository-root `.env`. To reuse an existing store, set `GEMINI_FILE_SEARCH_STORE` to its resource name under `fileSearchStores/`. Leave the store setting unset to create a store on the first eligible upload. Keep `.env` local.

Run offline tests with `python -m pytest -q`. A separate smoke run is opt-in and needs live authorization:

```powershell
python main.py --index --article-limit 3 --output-dir data/articles-index-smoke
```

Use an isolated store and fresh output directory. Check the exit status, discovery status, saved files, and indexed, failed, unresolved and not-attempted counts. A capped source run may not select the YouTube guide. For the screenshot, confirm article `360051014713` is in the API-populated store before asking its exact question in AI Studio. Select the approved store in AI Studio if direct selection is available there. If store attachment is unavailable, keep the screenshot blocked and record the observed limitation. An API result is separate integration evidence.

If access is denied, review the sanitized provider error and stop before incurring paid charges. For an unresolved write, inspect operation or document references before repeating a write. Keep the resource name for intentional store reuse. For the CLI demo, set the intended existing deployment store and run `python -m src.assistant`. For a scheduled job, use the [Railway runbook](../../docs/RAILWAY-DEPLOYMENT.md). [Live acceptance criteria](test-plan.md)
