# Answer a support question

**Trigger and actors.** A user asks a support question in the selected provider UI. The assistant uses the uploaded knowledge store.

**Preconditions.** Configure the exact assignment prompt and verify that relevant articles are indexed with their canonical URLs.

**Success path.** Retrieve relevant documentation, provide concise evidence-based guidance, and cite the supporting articles on up to three `Article URL:` lines. Keep the response within the bullet limit and link to detailed instructions when needed.

**Alternates and failure.** If documentation is missing, say so. Ask a short clarification when useful. For account-action requests, give documented manual guidance when available. If retrieval fails, surface the lack of evidence without guessing.

**Postconditions and evidence.** Support claims trace to indexed public documents and no product state changes. Record the exact prompt, answer and citations for evaluation. For REQ-05, ask “How do I add a YouTube video?” and capture the cited response in the provider UI. [Requirements](../../docs/business/scope-and-requirements.md#assignment-requirements) · [Evaluation](../../docs/business/chatbot-evaluation.md#representative-questions)

**Modules.** [Assistant query](../modules/assistant-query.md), [knowledge indexing](../modules/knowledge-indexing.md).
