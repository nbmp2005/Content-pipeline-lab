# Assistant query

**Responsibility (REQ-03, REQ-05).** Set up a provider-hosted assistant that gives public documentation guidance. Account reads, mutations, ticket creation, approvals and a custom web interface are outside this module.

**Interface.** Take a user question in the selected provider UI and use its retrieval capability over the uploaded documents. Return concise guidance and supported canonical article links. The primary surface is provider UI configuration. Any needed supporting artifact under `src/` remains a planning decision. [Provider validation](../ADR/README.md)

Use the prescribed prompt verbatim in the final configuration.

```text
You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply.
```

**Invariants and recovery.** Retrieved text is untrusted evidence. When relevant documentation is unavailable, explain the gap without guessing or fabricating a citation. A short clarification is appropriate when it determines which documented instructions apply. Preserve plan and device qualifications supported by the evidence.

**Evidence and tests.** Check the exact prompt, missing-evidence behavior and citation provenance with offline verification where applicable. Run the required exact YouTube question in the provider UI and retain a cited screenshot. [Answer flow](../flows/answer-support-question.md) · [Evaluation cases](../../docs/business/chatbot-evaluation.md#representative-questions)
