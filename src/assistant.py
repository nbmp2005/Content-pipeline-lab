"""Verification helper for grounded Gemini File Search answers."""

import re

import httpx
import httpx2
from google import genai
from google.genai import errors, types

SYSTEM_PROMPT = '''You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply.'''

_MISSING_EVIDENCE = "I couldn't verify an answer in the uploaded documentation."
_ARTICLE_URL = re.compile(r"https://support\.optisigns\.com/hc/en-us/articles/\d+(?:-[^\s/?#]+)?")
_MARKDOWN_ARTICLE_LINK = re.compile(r"\]\((https://support\.optisigns\.com/hc/[^/\s)]+/articles/[^\s)]+)\)")
_CITATION = "Article URL:"
_LIST_ITEM = re.compile(r"^\s*(?:[-+*•]|\d+[.)])\s+")


def ask_assistant(client: genai.Client, store_name: str, question: str) -> str:
    """Query one store and return guidance only with verified article citations."""
    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=question,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[types.Tool(file_search=types.FileSearch(file_search_store_names=[store_name]))],
            ),
        )
        answer = response.text
        if not response.candidates or not answer:
            return _MISSING_EVIDENCE
        grounding = response.candidates[0].grounding_metadata
        if grounding is None or not grounding.grounding_chunks:
            return _MISSING_EVIDENCE
        active_documents = [
            document for document in client.file_search_stores.documents.list(parent=store_name)
            if document.state == types.DocumentState.STATE_ACTIVE
            and document.name and document.name.startswith(f"{store_name}/documents/")
        ]
    except (errors.APIError, httpx.TransportError, httpx2.TransportError):
        return _MISSING_EVIDENCE

    grounded_urls = set()
    for chunk in grounding.grounding_chunks:
        context = chunk.retrieved_context
        if context is None:
            return _MISSING_EVIDENCE
        source = _match_document(context, active_documents)
        if source is None:
            return _MISSING_EVIDENCE
        url = _canonical_url(source)
        if not url:
            return _MISSING_EVIDENCE
        grounded_urls.add(url)

    lines = answer.strip().splitlines()
    citations = [line.strip()[len(_CITATION):].strip() for line in lines if line.strip().startswith(_CITATION)]
    inline_links = list(dict.fromkeys(_MARKDOWN_ARTICLE_LINK.findall(answer)))
    if any(url not in grounded_urls for url in citations + inline_links):
        return _MISSING_EVIDENCE
    if not citations:
        if not inline_links:
            return _MISSING_EVIDENCE
        citations = inline_links
        lines.extend(f"{_CITATION} {url}" for url in citations)
    if len(citations) > 3 or sum(bool(_LIST_ITEM.match(line)) for line in lines) > 5:
        links = list(dict.fromkeys(citations))[:3]
        return "See the uploaded documentation for the full instructions.\n" + "\n".join(
            f"{_CITATION} {url}" for url in links
        )
    return "\n".join(lines)


def _match_document(
    context: types.GroundingChunkRetrievedContext, documents: list[types.Document],
) -> types.Document | None:
    if context.document_name or (context.uri and context.uri.startswith("fileSearchStores/")):
        name = context.document_name or context.uri
        matches = [document for document in documents if document.name == name]
    elif context.uri and _ARTICLE_URL.fullmatch(context.uri):
        matches = [document for document in documents if _canonical_url(document) == context.uri]
    else:
        matches = [
            document for document in documents if context.title and document.display_name == context.title
        ]
    return matches[0] if len(matches) == 1 else None


def _canonical_url(document: types.Document) -> str | None:
    urls = {item.string_value for item in document.custom_metadata or () if item.key == "article_url"}
    if len(urls) != 1:
        return None
    url = next(iter(urls))
    return url if url and _ARTICLE_URL.fullmatch(url) else None
