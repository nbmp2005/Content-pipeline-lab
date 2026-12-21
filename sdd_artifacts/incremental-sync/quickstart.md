# Incremental Sync quickstart

Use Python 3.12 and `python -m pip install -r requirements-dev.txt`. Keep `GEMINI_API_KEY` and the explicit `GEMINI_FILE_SEARCH_STORE` in the process environment or local `.env`. Use one state directory per store and retain the JSON manifest across runs. The default is `state/`, with `--state-dir` for an isolated directory.

Run `python -m pytest -q` for offline verification. A future opt-in provider check requires separate authorization and an isolated store. Example:

```powershell
python main.py --sync --article-limit 3 --output-dir .cache/articles-sync-smoke --state-dir .cache/sync-smoke-state
```

An authorized replacement check additionally uses `--allow-replacement`. Keep this option off for runs without authorization to retire an old document. Check discovery status, add/update/skip and failure counts, the process exit code, and the stored pending references before trying again. For a pre-existing store, obtain reviewed baseline evidence before seeding confirmed hashes. An unresolved attempt or corrupt manifest needs reconciliation or recovery before another write. The local lock is released by the OS when the process ends.

See the [Railway runbook](../../docs/RAILWAY-DEPLOYMENT.md) for the deployed job and persistent volume. Keep the AI Studio screenshot tracked separately. [Test plan](test-plan.md)
