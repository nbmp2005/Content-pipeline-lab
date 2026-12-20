# Planned quickstart

These commands are for the implemented feature. Use Python 3.12 from the repository root. Add `requirements.txt` for HTTPX, Beautiful Soup and markdownify, and `requirements-dev.txt` for runtime requirements plus pytest when implementing the approved plan.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

## Explicit live runs after implementation

The following commands contact the public Help Center. No credentials are needed. Use fresh output directories for each run whose results will be reviewed.

```powershell
# Small opt-in smoke run
.\.venv\Scripts\python.exe main.py --article-limit 3 --output-dir data/articles-smoke

# Submission evidence. Use 35 selected articles and confirm at least 30 saves.
.\.venv\Scripts\python.exe main.py --article-limit 35 --output-dir data/articles-submission

# Full public English corpus, using the default data/articles/ output
.\.venv\Scripts\python.exe main.py
```

Inspect the final summary and sample files. The limit caps selections. Successful saves can be lower. Check the run's failures and recount valid files in the fresh submission directory before claiming the 30-file minimum. For throttling or a source outage, review the reported wait or failure and rerun when appropriate. For a write failure, check output directory permissions or file locks. No scheduler or persistent sync state configuration is needed for this feature.
