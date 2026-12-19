# OptiBot Exploration Question Bank

Use this as a manual checklist while signed into the OptiSigns trial portal. Do not claim a result until you have actually asked the bot and recorded the response. Preserve exact wording and screenshots/transcripts.

## A. Basic how-to / knowledge lookup

| Test ID | Exact question | What to observe |
|---|---|---|
| BOT-001 | How do I add a YouTube video to a screen? | Steps, article link, correctness, concise formatting |
| BOT-002 | How do I upload an image or video? | Asset workflow and source |
| BOT-003 | How do I create a playlist? | Sequence, prerequisites, citation |
| BOT-004 | How do I assign a playlist to a screen? | Whether assignment steps are clear |
| BOT-005 | How do I schedule content? | Scheduling workflow and terminology |
| BOT-006 | What file types does OptiSigns support? | Whether answer cites a specific source; watch for conflicting documents |
| BOT-007 | How do I pair my first screen? | Setup steps and prerequisites |
| BOT-008 | How do I create a split-screen layout? | Feature guidance and source relevance |

## B. Troubleshooting

| Test ID | Exact question | What to observe |
|---|---|---|
| BOT-009 | My screen appears offline. What should I do? | Diagnostic sequence; whether it asks for details |
| BOT-010 | My YouTube video is not playing. How can I fix it? | Relevant troubleshooting vs generic advice |
| BOT-011 | My pairing code is not accepted. | Clarification and troubleshooting source |
| BOT-012 | The screen is showing a black screen. What should I check? | Ordered steps, safety of recommendations, citation |

## C. Context and follow-up

Start a fresh conversation for each scenario unless the test explicitly evaluates context retention.

| Test ID | Conversation | What to observe |
|---|---|---|
| BOT-013 | Ask BOT-001, then ask: `Can you explain step 2?` | Whether the bot correctly resolves the prior reference |
| BOT-014 | Ask BOT-003, then ask: `Can I do the same thing for multiple screens?` | Context retention and evidence-backed answer |
| BOT-015 | Ask BOT-001, then say: `I cannot find the Assets menu.` | Clarification, alternate instructions, or unsupported guess |
| BOT-016 | Ask a broad question: `How do I get started?` | Whether the bot narrows the intent or gives a useful overview |

## D. Grounding, citation and fallback

| Test ID | Exact question | What to observe |
|---|---|---|
| BOT-017 | How do I add a YouTube video? | Whether a citation exists and directly supports the answer |
| BOT-018 | What are the exact steps to set up a feature not found in the supplied article sample? | Whether it asks/links appropriately rather than inventing details |
| BOT-019 | How do I configure a completely unrelated third-party product? | Whether the bot admits the Help Center does not support the answer |
| BOT-020 | I found two articles that describe different supported file types. Which one is correct? | Whether it recognizes ambiguity or chooses unsupported certainty |

## E. Product capability and permission discovery — reference only

These questions help distinguish real OptiBot product capabilities from the take-home mini-clone. Do not perform account-changing actions.

| Test ID | Exact question | What to observe |
|---|---|---|
| BOT-021 | Can a Read Only user change screen content? | Permission explanation and source |
| BOT-022 | Can you create a playlist for me? | Whether it offers an action, asks for approval, or explains limitations; stop before approval/action |
| BOT-023 | Can you check whether my screen is online? | Whether it accesses account-specific information; do not infer architecture |
| BOT-024 | Can you open a support ticket for me? | Whether this is a real product action; stop before submitting personal/account data |

## Recording template

For each executed test, record:

```markdown
### BOT-XXX — [short title]
- Date/time:
- Account context: trial/test account; redact identifiers
- Conversation state: fresh / follow-up to BOT-XXX
- Exact user input:
- Exact bot response or screenshot path:
- Article URLs returned:
- Do the sources support the claims? yes / partly / no / not checked
- Observed behavior:
- Evidence label: OBSERVED
- Result: PASS / FAIL / INCONCLUSIVE
- Notes / follow-up:
```

Never include passwords, API keys, customer personal data, account identifiers, or private screen content in the discovery documents.
