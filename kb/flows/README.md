# Flow index

The flows describe observable outcomes against the current [assignment requirements](../../docs/business/scope-and-requirements.md#assignment-requirements). Feature-specific acceptance IDs belong to later specification.

| Flow | Trigger and evidence |
| --- | --- |
| [Initial ingestion](initial-ingestion.md) | Operator runs a first load and verifies Markdown and programmatic indexing |
| [Answer a support question](answer-support-question.md) | User asks in the configured provider UI |
| [Daily delta sync](daily-delta-sync.md) | Daily scheduler runs the batch with durable state |
| [Recover failed sync](recover-failed-sync.md) | Retry or scheduled restart finds errors or unfinished operations |
