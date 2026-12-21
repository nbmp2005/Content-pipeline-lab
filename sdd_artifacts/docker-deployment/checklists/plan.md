# Docker & Deployment plan checklist

- [x] Three implementation groups trace to the approved requirements. Existing Gemini lifecycle and chunking are reused.
- [x] Image inputs, credential precedence, Linux mount checks, manifest pairing and process exit are specified.
- [x] Railway cron, single instance, volume attachment, restart policy and evidence publication are documented as proposed settings.
- [x] Offline TDD and failure checks cover missing mount, bad pairing, absent credentials and nonzero exit.
- [x] The project owner verified two one-shot manual Railway executions using the `/data` volume and reported the configured daily UTC cron.
- [x] Sanitized manual-run summaries exist and the README links to the last run.
- [x] The published README and both evidence files were verified signed out.
- [ ] Observe a scheduled automatic execution. The account tier and costs were not supplied in the deployment report.
- [ ] The AI Studio screenshot remains outstanding as a separate submission requirement.
