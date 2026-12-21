"""Verification helper for grounded Gemini File Search answers."""

import re
import sys
from collections.abc import Callable
from time import sleep
from typing import TypeVar

import httpx
import httpx2
from google import genai
from google.genai import errors, types

from src import knowledge_indexing as indexing

SYSTEM_PROMPT = '''You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply.'''

_MISSING_EVIDENCE = "I couldn't verify an answer in the uploaded documentation."
_ARTICLE_URL = re.compile(r"(https://support\.optisigns\.com/hc/en-us/articles/\d+)(?:-[^\s/?#]+)?")
_MARKDOWN_ARTICLE_LINK = re.compile(r"\]\((https://support\.optisigns\.com/hc/[^/\s)]+/articles/[^\s)]+)\)")
_CITATION = "Article URL:"
_LIST_ITEM = re.compile(r"^\s*(?:[-+*•]|\d+[.)])\s+")


_PROVIDER_ERRORS = {
    401: "Gemini authentication failed. Check your API key.",
    403: "Gemini denied access. Check your project and store permissions.",
    429: "Gemini rate limit or quota reached. Try again later.",
    503: "Gemini is temporarily unavailable. Please try again shortly.",
}
_Result = TypeVar("_Result")


def _retry_unavailable(request: Callable[[], _Result]) -> _Result:
    for delay in (1, 2):
        try:
            return request()
        except errors.APIError as exc:
            if exc.code != 503:
                raise
            sleep(delay)
    return request()


def ask_assistant(client: genai.Client, store_name: str, question: str) -> str:
    """Query one store and return guidance only with verified article citations."""
    try:
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[types.Tool(file_search=types.FileSearch(file_search_store_names=[store_name]))],
        )
        response = _retry_unavailable(lambda: client.models.generate_content(
            model="gemini-3.1-flash-lite", contents=question, config=config,
        ))
        answer = response.text
        if not response.candidates or not answer:
            return _MISSING_EVIDENCE
        grounding = response.candidates[0].grounding_metadata
        if grounding is None or not grounding.grounding_chunks:
            return _MISSING_EVIDENCE
        active_documents = _retry_unavailable(lambda: [
            document for document in client.file_search_stores.documents.list(parent=store_name)
            if document.state == types.DocumentState.STATE_ACTIVE
            and document.name and document.name.startswith(f"{store_name}/documents/")
        ])
    except errors.APIError as exc:
        return _PROVIDER_ERRORS.get(exc.code, "Gemini could not complete the request.")
    except (httpx.TransportError, httpx2.TransportError):
        return "Could not reach Gemini. Please try again shortly."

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
    citation_lines = {
        index: line.strip()[len(_CITATION):].strip()
        for index, line in enumerate(lines) if line.strip().startswith(_CITATION)
    }
    inline_links = list(dict.fromkeys(_MARKDOWN_ARTICLE_LINK.findall(answer)))
    verified = {}
    for url in dict.fromkeys([*citation_lines.values(), *inline_links]):
        canonical = _verify_citation(url, grounded_urls)
        if canonical is None:
            return _MISSING_EVIDENCE
        verified[url] = canonical

    if inline_links:
        lines = [_MARKDOWN_ARTICLE_LINK.sub(lambda link: f"]({verified[link[1]]})", line) for line in lines]
    citations = []
    for index, url in citation_lines.items():
        canonical = verified[url]
        lines[index] = lines[index].replace(url, canonical, 1)
        citations.append(canonical)
    if not citations:
        if not inline_links:
            return _MISSING_EVIDENCE
        citations = list(dict.fromkeys(verified[url] for url in inline_links))
        lines.extend(f"{_CITATION} {url}" for url in citations)
    if len(citations) > 3 or sum(bool(_LIST_ITEM.match(line)) for line in lines) > 5:
        links = list(dict.fromkeys(citations))[:3]
        return "See the uploaded documentation for the full instructions.\n" + "\n".join(
            f"{_CITATION} {url}" for url in links
        )
    return "\n".join(lines)


def _verify_citation(url: str, grounded_urls: set[str]) -> str | None:
    if url in grounded_urls:
        return url
    # The Help Center also accepts a URL containing just the article ID.
    match = _ARTICLE_URL.fullmatch(url)
    if match and match[1] == url:
        matches = [canonical for canonical in grounded_urls if canonical.startswith(f"{url}-")]
        if len(matches) == 1:
            return matches[0]
    return None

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


def main() -> int:
    """Run an interactive API demonstration against a configured store."""
    try:
        config = indexing.load_gemini_config()
        if not config.store_name:
            raise indexing.GeminiSetupError("Set GEMINI_FILE_SEARCH_STORE to an existing store.")
        with indexing.open_gemini_client(config) as client:
            store_name = indexing.resolve_store(client, config)
            print("Ask a Help Center question. Type /quit to exit.")
            while True:
                question = input("You: ").strip()
                if question == "/quit":
                    break
                if question:
                    print(ask_assistant(client, store_name, question))
    except (EOFError, KeyboardInterrupt):
        print()
    except indexing.GeminiSetupError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (httpx.TransportError, httpx2.TransportError):
        print("Could not reach Gemini to check the configured store.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
