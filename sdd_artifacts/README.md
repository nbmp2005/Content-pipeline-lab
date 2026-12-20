# SDD artifacts

One directory per feature, created by `$sdd-specify` after BA discovery and KB review. Expected feature artifacts include `spec.md`, `checklists/requirements.md`, `plan.md`, `research.md`, `data-model.md` (when relevant), `contracts/`, `test-plan.md`, `quickstart.md`, and `tasks.md`.

The verification skills create `sdd_artifacts/<feature>/reports/` as needed. Store reports there with dates and links to exact requirement IDs, test names, file paths, and evidence.

| Path within the feature | Contents |
| --- | --- |
| `reports/tdd-evidence.md` | Append-only Red, Green, and Refactor evidence |
| `reports/test-review.md` | Independent test-quality review |
| `reports/analysis-report.md` | Cross-artifact consistency audit |
| `reports/convergence-report.md` | Convergence findings and remediation priorities |
| `reports/implementation-notes.md` | Implementation deviations or proposed follow-up, when needed |
