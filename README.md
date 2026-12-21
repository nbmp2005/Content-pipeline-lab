# Content Pipeline Lab

A Python batch pipeline that saves public OptiSigns Help Center articles as Markdown and can index them in Gemini File Search.

## Local setup

Use Python 3.12 in a virtual environment. Install the application and test dependencies with `python -m pip install -r requirements-dev.txt`.

For indexing, copy `.env.sample` to `.env` and set `GEMINI_API_KEY` or `API_KEY`. Optionally set `GEMINI_FILE_SEARCH_STORE` to the full resource name of a compatible store. The process environment takes precedence over `.env`. Keep `.env` local.

## Run and verify

```text
python main.py --article-limit 3
python -m pytest -q
```

The first command fetches public articles and saves Markdown to `data/articles/`. The test suite uses offline fixtures and mocks. For an authorized live indexing run, use `python main.py --index --article-limit 3 --output-dir data/articles-index-smoke`. This uploads only Markdown saved in that run. With no store configured, the pipeline creates one when the first saved article is ready and prints its resource name.

Gemini manages embeddings with `gemini-embedding-001` and splits each Markdown document into chunks of up to 512 tokens with 100 tokens of overlap. The run reports confirmed active documents and prints `Provider chunks: unavailable` when Gemini supplies no complete chunk count for those documents.

For an authorized incremental run, set `GEMINI_FILE_SEARCH_STORE` explicitly and use `python main.py --sync --article-limit 3`. Keep the store-scoped JSON manifest in `state/` between runs, or use `--state-dir` to select another persistent directory. Use `--allow-replacement` only when authorized to retire old versions. Existing documents without a verified content baseline are preserved and reported as unresolved. [Sync plan and setup](sdd_artifacts/incremental-sync/quickstart.md)

## Docker and Railway

The image runs one sync and exits. It requires a `/data` volume paired with the configured store. [Build, verify and configure the daily Railway job](docs/RAILWAY-DEPLOYMENT.md)

The cited Google AI Studio screenshot and hosted daily job logs remain outstanding. [Feature 02 verification](sdd_artifacts/ai-indexing-assistant/reports/implementation-notes.md)
