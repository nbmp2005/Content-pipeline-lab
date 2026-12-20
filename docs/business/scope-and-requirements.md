# Scope and requirements

The take-home asks for a customer-support assistant grounded in uploaded OptiSigns Help Center articles, plus a deployed job that refreshes the knowledge store daily. The assignment is scoped to about eight focused hours. If time runs short, submit the work completed and identify what was cut. The five-page PDF controls submission and grading. The labels in these reports distinguish `ASSIGNMENT` requirements, `DOCUMENTED` official guidance, `OBSERVED` public-site, API, or user-supplied OptiBot evidence, `INFERRED` proposals, and `UNKNOWN` gaps. [Original assignment](../assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf)

## Assignment requirements

| ID | Requirement | PDF location |
| --- | --- | --- |
| REQ-01 | **OptiSigns warm-up completed.** The user confirmed the trial chat and supplied eight authenticated OptiBot observations. The separate instruction to open a free OpenAI or Google Gemini account remains unverified. | p. 2, §0. [Warm-up evidence](optibot-observations.md) |
| REQ-02 | Retrieve at least 30 articles from `support.optisigns.com`. Convert each to clean Markdown and save it to a Markdown file. `<slug>.md` is an example naming scheme. Preserve relative links, code blocks, and headings. Remove navigation and ads. Zendesk API access is an explicit hint. | pp. 2–3, §1 |
| REQ-03 | Set up the assistant in OpenAI Playground or Google AI Studio and use the prescribed system prompt verbatim. | p. 3, §2 |
| REQ-04 | Use a Python script to upload the Markdown via API to OpenAI Vector Store or the Gemini equivalent, so the files are available in the assistant's knowledge store. Manual UI upload is excluded. Choose a chunking strategy, explain it in the README, and log how many files and chunks were embedded. | p. 3, §2 |
| REQ-05 | In the selected provider's UI, ask exactly “How do I add a YouTube video?” and capture a screenshot showing a correct answer with cited article URLs. | p. 3, §2 and p. 4, Deliverables |
| REQ-06 | Put the scraper and uploader behind `main.py` and provide a Dockerfile. A container run with an API key supplied through the environment must run the job once and exit with status 0 on success. The assignment illustrates this with `docker run -e API_KEY=... main.py`. | p. 4, §3 and Deliverables |
| REQ-07 | Deploy and schedule the job once a day on DigitalOcean or another cloud/public host. Each run re-scrapes, detects new or updated articles, and uploads only the delta. A hash and `Last-Modified` are example change signals. Log added, updated, and skipped counts, and provide a link to job logs or the last-run artifact. | p. 4, §3 |
| REQ-08 | Submit a GitHub repository with a cryptic name that avoids “optisigns”, clear commits, a `.env.sample`, and no hard-coded keys. Include the Dockerfile and cited-answer screenshot. Keep the README to one page or less with setup, local run instructions, the daily job logs link, the screenshot, and the chunking explanation from REQ-04. | p. 3, §2 and p. 4, Deliverables |

### Prescribed system prompt

```text
You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply.
```

### Grading

The PDF states a **70-point pass bar**. The four base criteria total 70 points. Tests are the listed 5-point bonus. [Assignment, pp. 4–5](../assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf#page=4)

| Area | Points |
| --- | ---: |
| Scrape and clean quality | 25 |
| Working API-based vector-store upload | 20 |
| Daily job deployment and logs | 15 |
| Code clarity and README | 10 |
| Bonus tests | +5 |

## Scope boundary

- In scope are fact lookup, how-to guidance, general troubleshooting grounded in public documents, and article citations. Explaining how a user can create a playlist or pair a screen is within scope.
- Excluded are account access and management, private screen status, user authentication, role or billing administration, screen management, direct creation or editing of assets, playlists or schedules, publishing, ticket creation, approval flows, dashboards, and a separate web UI.
- Repository rules add source metadata preservation, idempotent sync with persistent state, retry safety, and TDD for behavior changes. The grading treatment of tests is separate from this repository policy. [Repository instructions](../../AGENTS.md)

## Unresolved for review

| ID | Status | Question and impact |
| --- | --- | --- |
| OQ-01 | `INFERRED` | Is `en-us` with a broad sample of common help topics sufficient for the first 30 or more articles? The PDF specifies a minimum count and leaves locale, coverage, and the continuing article-selection rule open. |
| OQ-02 | `UNKNOWN` | Which provider workflow supports API-loaded knowledge, the required UI screenshot, and honest embedding-count evidence? Verify file and chunk count availability before committing to an approach. |
| OQ-03 | `UNKNOWN` | Is a broader screenshot set expected? §2 names one YouTube screenshot, while the deliverables table says “sample questions.” REQ-05 captures the explicit minimum. |
| OQ-04 | `UNKNOWN` | Which public host will give the daily job persistent state and a reviewer-accessible logs or last-run artifact link? |
| OQ-05 | Closed | Eight user-reported interactions establish completion of the OptiSigns warm-up. Screenshots, exact timestamps, and independent account-state verification were unavailable. The provider-UI screenshot in REQ-05 remains pending. [Warm-up evidence](optibot-observations.md) |
| OQ-06 | `INFERRED` | Is a paginated public listing with content comparison sufficient for the daily delta? The documented incremental route returned 401 anonymously on this host. See [source analysis](source-analysis.md#public-api). |
