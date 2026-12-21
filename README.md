# Content Pipeline Lab

A Python support assistant and daily sync job. Zendesk HTML becomes Markdown, SHA-256 detects changes, and Gemini File Search grounds answers.

## Quick start (Windows PowerShell)

Use Python 3.12 and your own Gemini API key. Supply the full name of a File Search Store accessible to that key. Keep `.env` local. Process variables take precedence.

```powershell
git clone https://github.com/nbmp2005/Content-pipeline-lab.git
cd Content-pipeline-lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.sample .env }
notepad .env
```

Set `GEMINI_API_KEY` (or `API_KEY`) and `GEMINI_FILE_SEARCH_STORE` in `.env`. For **initial indexing**, use your own empty store or leave the store variable blank to create one on the first upload.

```powershell
python main.py --article-limit 35 --output-dir .cache/scrape
python main.py --index --article-limit 35 --output-dir .cache/index
```

Scrape-only needs no key. `--index` scrapes again and uploads the Markdown it saves. If it creates a store, copy the printed resource name into `.env`.

**Query an existing store.** Set `GEMINI_FILE_SEARCH_STORE` to your populated store, then run `python -m src.assistant`. Ask `How do I add a YouTube video?` if that guide is indexed, or ask about an article in your sample. Type `/quit` to exit.

**Sync.** In `.env`, select a separate empty store or one paired with the manifest. Repeat this command on later runs.

```powershell
python main.py --sync --article-limit 35 --state-dir .cache/sync-state --output-dir .cache/sync
```

**Docker alternative.** Use an empty store for a new volume, or reuse its matching store and volume. The default run scans the full corpus.

```powershell
docker build -t content-pipeline .
docker run --rm --env-file .env -v content-pipeline-data:/data content-pipeline
```

**Offline tests.** Install the dev pins and use a fresh test directory.

```powershell
python -m pip install -r requirements-dev.txt
New-Item -ItemType Directory -Force .cache | Out-Null
python -m pytest -q -p no:cacheprovider --basetemp ".cache/pytest-$([guid]::NewGuid())"
```

## Deployment and evidence

Railway mounts `/data` and runs once per trigger. Cron is set for 00:00 UTC daily. Gemini uses 512-token chunks, 100-token overlap, and `gemini-embedding-001`. Logs show indexed files and label missing chunk counts unavailable.

[Railway and Docker setup](docs/RAILWAY-DEPLOYMENT.md) | [First-run log](docs/evidence/railway-first-run.md) | [Unchanged-run log](docs/evidence/railway-last-run.md) | [Full-run history](docs/evidence/railway-full-run.md) | [CLI results](sdd_artifacts/ai-indexing-assistant/reports/chatbot-demo.md)

Pending: AI Studio screenshot and automatic cron evidence. [Submission checklist](docs/submission-audit.md)
