# Docker & Deployment · 2026-12-21

- **Tasks executed:** T001–T008. T009 Railway validation and T010 publication are open.
- **What worked:** An exec-form entry point let Docker pass arguments and propagate the Python process exit status. A real Linux volume and two network-disabled fixture containers demonstrated unchanged reruns.
- **Failures and root causes:** The old configuration ignored `API_KEY`. A directory exception in `.dockerignore` reopened nested content until a subsequent `src/**` rule excluded it before explicit file exceptions. A stopped or sandbox-inaccessible Docker daemon and an inaccessible pytest temp/cache path initially blocked image tests.
- **Test evidence:** [TDD evidence](../../sdd_artifacts/docker-deployment/reports/tdd-evidence.md) and [implementation notes](../../sdd_artifacts/docker-deployment/reports/implementation-notes.md).
- **Deviations from plan:** The opt-in harness uses a test-only fixture loaded at Python startup. It stays outside the production build context. A fresh pytest temp path and disabled pytest cache were used for host-level Docker tests.
- **Assumptions corrected:** The Docker CLI being installed did not establish Docker daemon access. A build-context path check needed dummy files under allowed directories to catch descendant matching.
- **Security and reliability:** The deployment guard checks volume access before provider setup. The locked manifest and complete provider inventory must agree before writes. Keep raw Railway logs private and use sanitized summaries for submission.
- **KB and ADR follow-up:** Reconcile the KB's proposed hosting and persistence entries with the Railway decision and observed live results after review.
- **Remaining blockers:** Verify Railway tier and cost, deployment approval, live schedule and volume behavior, and authorized publication. The AI Studio screenshot remains outstanding.
