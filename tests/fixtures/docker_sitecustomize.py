"""Replace external calls when mounted as sitecustomize in Docker tests."""

import atexit
import json
import os
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import httpx
from google.genai import types

from src import knowledge_indexing as indexing

STORE = "fileSearchStores/fixture-store"
fixture = Path(__file__).with_name("zendesk-pages.json")
pages = json.loads(fixture.read_text(encoding="utf-8"))
source = dict(pages["terminal"], articles=[pages["initial"]["articles"][0]])
documents_file = Path(os.getenv("FIXTURE_DOCUMENTS", "/tmp/fixture-documents.json"))
documents = json.loads(documents_file.read_text()) if documents_file.exists() else {}
uploads = retirements = 0


def source_request(request):
    assert request.method == "GET" and request.url.path.endswith("/en-us/articles.json")
    return httpx.Response(200, json=source)


original_client = httpx.Client


def mock_client(**kwargs):
    kwargs["transport"] = httpx.MockTransport(source_request)
    return original_client(**kwargs)


def list_documents(*, parent):
    assert parent == STORE
    return [types.Document.model_validate(document) for document in documents.values()]


def get_document(*, name):
    return types.Document.model_validate(documents[name])


def delete_document(*, name):
    global retirements
    retirements += 1
    raise AssertionError("offline acceptance does not authorize replacement")


def upload_document(client, store, article, path, *, attempt_id="initial-index", **kwargs):
    global uploads
    assert store == STORE and path.is_file()
    uploads += 1
    name = f"{store}/documents/article-{article.article_id}"
    metadata = {"locale": article.locale, "article_id": str(article.article_id), "upload_attempt_id": attempt_id}
    documents[name] = {"name": name, "state": "STATE_ACTIVE", "custom_metadata": [
        {"key": key, "string_value": value} for key, value in metadata.items()
    ]}
    documents_file.write_text(json.dumps(documents))
    return indexing.IndexingResult(article.article_id, article.locale, attempt_id, store,
                                   outcome="indexed", document_name=name)


httpx.Client = mock_client
remote = SimpleNamespace(list=list_documents, get=get_document, delete=delete_document)
indexing.open_gemini_client = lambda config: nullcontext(SimpleNamespace(file_search_stores=SimpleNamespace(documents=remote)))
indexing.resolve_store = lambda client, config: STORE
indexing.upload_document = upload_document
atexit.register(lambda: print(f"Fixture uploads: {uploads} | Fixture retirements: {retirements}"))
