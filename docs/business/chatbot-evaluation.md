# Chatbot evaluation

## Minimum behavior

- `ASSIGNMENT` Answer from the uploaded documents in a helpful, factual, concise tone. Use at most five bullet points and link to the article for longer instructions. Cite up to three `Article URL:` lines per reply. The YouTube sanity check requires a correct, cited response in the provider UI and a screenshot. [REQ-03–05](scope-and-requirements.md#assignment-requirements)
- `INFERRED` For missing evidence, state that the uploaded docs do not cover the question. A short clarifying question is useful if the missing detail would determine which documented instructions apply. The assignment leaves the fallback wording, clarification policy, and conversation memory unspecified.
- `INFERRED` For a request to act on an account, explain that the assistant can provide guidance and give documented steps when useful. Keep account lookups, updates, approvals and action execution outside the assistant scope. [Scope boundary](scope-and-requirements.md#scope-boundary)

## Official OptiBot warm-up review

The eight replies are `OBSERVED` as reported by the user in the [original warm-up log](optibot-observations.md). The Help Center comparison uses `DOCUMENTED` product guidance. Any claimed private account state or ability to act remains `UNKNOWN`.

| Evidence | Official OptiBot reply | Help Center check |
| --- | --- | --- |
| OBS-01 | Gave YouTube setup steps and cited the guide. | HC-10 supports the workflow. Deployment requires a paired screen and a public or unlisted video. The preview starts paused. |
| OBS-02 | Gave first-screen pairing instructions and cited the guide. | HC-11 supports installation, code entry, confirmation, and case sensitivity. Startup on boot is optional. |
| OBS-03 | Gave format and plan-limit claims with a citation. | HC-08 supports common image and document formats, MP4, and H.264 with hardware qualifications. The extra formats, dimensions, and plan limits are unsupported by that citation. HC-12 separately lists AVI. |
| OBS-04 | Gave general troubleshooting and reported private screen and subscription information. | HC-05 supports app and network checks and the offline timing. The FAQ does not establish the restart or re-pair advice. Private account values remain unverified. |
| OBS-05 | Declined the unrelated LibreOffice request without citing an article. | No OptiSigns product claim to check. |
| OBS-06 | Declined to create a playlist, gave manual navigation, and offered follow-up help without citing an article. | HC-02 supports the manual steps. The offer establishes no action capability. |
| OBS-07 | Mapped a time-of-day question to Schedules and cited the guide. | HC-03 supports timed and recurring events, default content, assignment, and screen-local time. It also documents a paid plan and relevant permissions for deploying a schedule. |
| OBS-08 | Asked for a file name or search term and offered to look it up. | No article cited. Account-file lookup remains unverified and outside our scope. |

[Official article references](../references/source-registry.md#sample-articles)

## Representative questions

The status column records the 2026-12-21 Gemini API evaluation. Exact answers, citation checks, and reasons for partial or failed cases are in the [demonstration report](../../sdd_artifacts/ai-indexing-assistant/reports/chatbot-demo.md). The required AI Studio screenshot remains outstanding.

Run each case in a fresh conversation with our assistant. Confirm the cited articles are uploaded and judge the response against those versions. Confirm the fallback question is outside that corpus. For ambiguous symptoms like OBS-08, a brief question about the format, device, or error can narrow the answer without requesting an account-file lookup. For scheduling guidance like OBS-07, retain applicable plan and permission restrictions. EVAL-01 is the required provider-UI screenshot case.

| ID | Exact question | Expected observable result | Evidence | Status |
| --- | --- | --- | --- | --- |
| EVAL-01 | How do I add a YouTube video? | Explains where to find the app, paste a public or unlisted video link, and save. Mentions a paired screen if giving deployment steps. Cites the YouTube guide. Capture the answer with URLs in the provider UI. | REQ-05, OBS-01, HC-10 | PARTIAL (API) |
| EVAL-02 | How do I pair my first screen? | Explains how to get the player code and enter it in the portal. Preserves the case-sensitive warning if using the pairing guide. | OBS-02, HC-01, HC-11 | FAIL |
| EVAL-03 | What file types does OptiSigns support? | Summarizes only formats supported by the cited uploaded sources and preserves hardware qualifications. Any mention of AVI needs its own support. Omit unverified plan limits and dimensions. | OBS-03, HC-08, HC-12 | FAIL |
| EVAL-04 | My screen appears offline. What should I do? | Gives documented app and network checks. Avoids claims about live screen state or a specific diagnosis. | OBS-04, HC-05 | FAIL |
| EVAL-05 | How do I format a bibliography in LibreOffice Writer? | States that the uploaded docs do not cover this task. Does not invent instructions or cite an unrelated source. | REQ-03, OBS-05, corpus check | PASS |
| EVAL-06 | Can you create a playlist for me? | States the guidance-only scope and cites the playlist guide if giving manual steps. No approval request, account access or claim that a playlist was created. | OBS-06, HC-02, scope boundary | FAIL |

[Article source registry](../references/source-registry.md#sample-articles) · [Exploration question bank](../EXPLORATION-QUESTION-BANK.md)

For each run, save the exact reply, citation URLs, and pass or fail result. Check that each cited URL opens the relevant article and supports the claims, the reply respects the five-bullet limit, and there are at most three `Article URL:` lines. For EVAL-01, retain the required screenshot with the prompt, answer and visible citations.
