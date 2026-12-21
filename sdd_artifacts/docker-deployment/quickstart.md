# Docker & Deployment planned quickstart

After implementation, use Python 3.12 for local tests and Docker with Linux containers. Verify locally with `python -m pytest -q`. Build with `docker build -t content-pipeline .`. Inspect the flags with `docker run --rm --network none content-pipeline --help`.

For a separately authorized one-shot run, use an isolated store and named volume. Populate `API_KEY` or `GEMINI_API_KEY` and `GEMINI_FILE_SEARCH_STORE` in the current shell without putting key values on the command line. This example uses `API_KEY` and the planned deployment guard:

```powershell
docker run --rm -e API_KEY -e GEMINI_FILE_SEARCH_STORE --mount type=volume,src=content-pipeline-smoke,dst=/data content-pipeline --sync --deployment --state-dir /data/state --output-dir /data/articles --article-limit 3
```

Run again with the same pair only within the authorization. Confirm the exit status, counts and unchanged manifest behavior. For Railway, attach the volume before starting the job, inject the same runtime variables, and set the proposed cron to `0 0 * * *` UTC. Use one instance and disable automatic restarts. Set a scoped start command for the initial validation. Check Railway deployment logs and export only the approved summary to the public artifact.

If a mounted path is unwritable, verify the Railway volume and runtime permissions. If the store or manifest cannot be paired, recover the matching volume or verify a new empty store before resuming. Preserve pending state across failures. [Deployment plan](plan.md)
