# Content Pipeline Lab

A Python batch pipeline that normalizes public OptiSigns Help Center articles to Markdown and syncs them to Gemini File Search.

## Local setup

Use Python 3.12 in a virtual environment. For Gemini operations, copy `.env.sample` to `.env` and set `GEMINI_API_KEY` or `API_KEY`. For sync, set `GEMINI_FILE_SEARCH_STORE` to the compatible store paired with your persistent manifest. Keep `.env` local.

```sh
python -m pip install -r requirements-dev.txt
python main.py --article-limit 3
python -m pytest -q
```

Markdown is saved to `data/articles/`. Add `--index` for a live upload or `--sync` for an incremental run. The sync manifest defaults to `state/`. [Sync setup](sdd_artifacts/incremental-sync/quickstart.md)

Gemini manages chunking with a 512-token maximum and 100-token overlap, and embeds with `gemini-embedding-001`. The batch reports confirmed indexed documents and labels the provider’s chunk count unavailable when Gemini omits it.

## Docker and Railway

Railway builds the Dockerfile from GitHub and runs one sync per invocation with a persistent `/data` volume. Daily cron is configured for 00:00 UTC. The first manual run indexed three articles and the second skipped all three. The automatic trigger remains unverified. [Deployment setup](docs/RAILWAY-DEPLOYMENT.md) · [First-run log](docs/evidence/railway-first-run.md) · [Last-run log](docs/evidence/railway-last-run.md)

Run `python -m src.assistant` with the existing submission store. The Google AI Studio screenshot remains outstanding. [Live demo results](sdd_artifacts/ai-indexing-assistant/reports/chatbot-demo.md)
