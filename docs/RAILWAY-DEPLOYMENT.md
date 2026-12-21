# Railway deployment

This service runs the Python sync once per trigger and exits. The project owner verified two manual executions using a three-article scope. Railway is connected to GitHub, uses the repository Dockerfile, mounts `/data`, and has daily cron configured at 00:00 UTC. The automatic trigger has yet to be observed. A historical full execution exited 1. The later Gemini inventory showed 399 active, 0 failed, and 0 pending. [Full-run evidence](evidence/railway-full-run.md) [First run](evidence/railway-first-run.md) · [Last run](evidence/railway-last-run.md)

## Verify locally

Use Docker with Linux containers and run from the repository root. The first build may fetch the base image and Python dependencies. Test containers run with networking disabled and use synthetic source and provider data.

```powershell
python -m pytest -q
docker build -t content-pipeline .
docker run --rm --network none content-pipeline --help
$env:RUN_DOCKER_TESTS = '1'
python -m pytest -q tests/test_docker_runtime.py
Remove-Item Env:RUN_DOCKER_TESTS
```

## Run the container locally

Set the runtime key and store in a private environment file. For this example, use an isolated test store paired with the named volume. The default container invocation runs one sync. The explicit command below caps the test run.

```powershell
docker run --rm --env-file .env --mount 'type=volume,source=content-pipeline-test,dst=/data' content-pipeline --sync --deployment --state-dir /data/state --output-dir /data/articles --article-limit 3
```

## Configure one cron service

For a new deployment, confirm Railway usage and volume costs and obtain authorization for the service, store and article scope before enabling it.

1. Prepare a separate Gemini File Search Store and independently confirm that its document inventory is empty before pairing it with a new volume. For an existing deployment, retain the volume and its manifest for that exact store. Keep the separate 31-document submission-validation store out of this setup.
2. Add one Railway service from the repository and use the root `Dockerfile`. Select one replica in one region and set the restart policy to **Never**. Leave the public domain, port and health check unset.
3. Attach one Railway Volume at `/data` before starting the app. The image writes Markdown to `/data/articles` and the store-scoped manifest to `/data/state`. Keep the same volume attached across runs.
4. In Railway Variables, set `GEMINI_FILE_SEARCH_STORE` to the full `fileSearchStores/<id>` resource name. Set `API_KEY` or `GEMINI_API_KEY` as a runtime secret. A nonempty runtime `GEMINI_API_KEY` takes precedence when both are present.
5. Use this Railway start command for an authorized three-article validation. Railway’s custom start command replaces the image command, so include the executable and all deployment arguments. The image default processes the full corpus. Omit the cap for an authorized full-corpus run. The current Railway dashboard override was not inspected during the final audit.

   ```text
   python -u main.py --sync --deployment --state-dir /data/state --output-dir /data/articles --article-limit 3
   ```

6. Run twice with the same store, volume and scope. Confirm active indexing and exit `0` on the first run. If the source content is unchanged, the second should report skips with zero uploads and retirements. Leave `--allow-replacement` unset unless explicitly authorized. Enable `0 0 * * *` for a daily run at 00:00 UTC (07:00 in Vietnam) and verify a scheduled execution exits. Railway skips a trigger while the previous execution is still running. [Cron Jobs](https://docs.railway.com/cron-jobs) · [Volumes](https://docs.railway.com/volumes) · [Start command](https://docs.railway.com/deployments/start-command)

## Recover state and collect evidence

If storage or pairing fails, confirm the `/data` mount and its write access and restore the matching store/volume pair. Preserve the manifest and its pending entries. If the original state is unavailable, use an independently verified empty store with a fresh volume after authorization. If the provider refuses the request or reports a quota error, stop validation and retain the outcome in private logs.

After an actual Railway execution, capture its outcome in `docs/evidence/railway-last-run.md`. Include the UTC start and finish, duration, discovery and scope, added, updated, skipped, failed, unresolved and confirmed indexing counts, and exit status when available. Label missing evidence and keep raw logs, credentials and private resource identifiers private. Verify the README link signed out after authorized publication. [Railway logs](https://docs.railway.com/observability/logs)
