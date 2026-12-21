# Docker & Deployment test plan

Write behavioral RED tests before production changes. Reuse pytest, temporary state directories, mocked Zendesk transport and fake Gemini inventory. Use fixed timestamps for fixtures. Run tests offline and record RED, GREEN and regression evidence. Docker build validation may fetch the base image and packages. Container test runs use `--network none` with fixtures and dummy credentials.

| Group | Offline verification | Authorized live gate |
| --- | --- | --- |
| 1. Container & Runtime | Extend `tests/test_knowledge_indexing.py` for both key names, precedence and missing credentials. Container checks cover default one-shot arguments, exit `0` and nonzero propagation, alternate modes, and no sentinel in image contents, history or logs. FR-001–002, NFR-001, AC-001–002. | No live calls needed for image acceptance. |
| 2. Persistent Data & Railway Scheduling | Extend `tests/test_incremental_sync.py` and `tests/test_scrape_markdown.py` for the mount gate, path escape, complete and incomplete inventory, empty versus populated store, safe pending recovery and unchanged reruns. Run two disposable containers against one local volume. FR-003–004, NFR-002, AC-003–004. | Verify single instance, volume write access, UTC schedule, a real scheduled execution and retained state. |
| 3. Deployment Evidence & Validation | Check run-log count preservation and review the artifact format with dummy data. Validate README references and absence of credentials. FR-005, NFR-001, AC-005. | Compare the sanitized artifact to the actual Railway execution. Check its published URL signed out. |

```powershell
python -m pytest -q tests/test_knowledge_indexing.py tests/test_incremental_sync.py tests/test_scrape_markdown.py
python -m pytest -q
docker build -t content-pipeline .
docker run --rm --network none content-pipeline --help
git diff --check
```

Use an offline fixture harness in the container to test the actual default command and exit codes. Help alone does not satisfy AC-001. Keep provider calls, Railway deployment, public publication and billing outside normal CI.
