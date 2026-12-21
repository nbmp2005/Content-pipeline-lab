from contextlib import nullcontext
from pathlib import Path
from unittest.mock import Mock, call

import httpx
import pytest
from google.genai import errors, types

from src import assistant
from src.assistant import ask_assistant
from src import knowledge_indexing as indexing

STORE = "fileSearchStores/test-store"
QUESTION = "How do I add a YouTube video?"
URL = "https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns"
DOC_TITLE = "en-us-360051014713.md"
ANSWER = f"- Open the YouTube app, paste the video URL, and save.\nArticle URL: {URL}"
MISSING = "I couldn't verify an answer in the uploaded documentation."


def document(article_url=URL, *, title=DOC_TITLE, state="STATE_ACTIVE", name="youtube"):
    return types.Document(
        name=f"{STORE}/documents/{name}", display_name=title, state=state,
        custom_metadata=[types.CustomMetadata(key="article_url", string_value=article_url)],
    )


def reply(text, *contexts):
    return types.GenerateContentResponse(candidates=[types.Candidate(
        content=types.Content(parts=[types.Part(text=text)]),
        grounding_metadata=types.GroundingMetadata(grounding_chunks=[
            types.GroundingChunk(retrieved_context=types.GroundingChunkRetrievedContext(**context))
            for context in contexts
        ]),
    )])


@pytest.fixture
def client():
    gemini = Mock()
    gemini.file_search_stores.documents.list.return_value = [document()]
    gemini.models.generate_content.return_value = reply(ANSWER, {"title": DOC_TITLE})
    return gemini


def test_exact_assignment_prompt_and_only_the_selected_store(client):
    extraction = Path(__file__).resolve().parents[1] / "docs/business/scope-and-requirements.md"
    prompt = extraction.read_text(encoding="utf-8").split("### Prescribed system prompt", 1)[1]
    expected = prompt.split("```text\n", 1)[1].split("\n```", 1)[0]

    assert ask_assistant(client, STORE, QUESTION) == ANSWER

    kwargs = client.models.generate_content.call_args.kwargs
    assert kwargs["model"] == "gemini-3.1-flash-lite"
    assert kwargs["contents"] == QUESTION
    config = kwargs["config"]
    assert config.system_instruction == expected
    assert len(config.tools) == 1
    assert config.tools[0].model_dump(exclude_none=True) == {
        "file_search": {"file_search_store_names": [STORE]},
    }
    assert client.file_search_stores.documents.list.call_args.kwargs["parent"] == STORE


def provider_error(code):
    error_type = errors.ServerError if code >= 500 else errors.ClientError
    return error_type(code, {"error": {"message": "private provider diagnostic"}})


def test_generation_recovers_after_two_503s(client, monkeypatch):
    delay = Mock()
    monkeypatch.setattr(assistant, "sleep", delay, raising=False)
    generate = client.models.generate_content
    generate.side_effect = [provider_error(503), provider_error(503), generate.return_value]

    assert ask_assistant(client, STORE, QUESTION) == ANSWER

    assert delay.call_args_list == [call(1), call(2)]
    assert generate.call_args_list == [generate.call_args] * 3
    client.file_search_stores.documents.list.assert_called_once_with(parent=STORE)


def test_generation_returns_temporary_error_after_retry_budget(client, monkeypatch):
    delay = Mock()
    monkeypatch.setattr(assistant, "sleep", delay, raising=False)
    generate = client.models.generate_content
    generate.side_effect = provider_error(503)

    result = ask_assistant(client, STORE, QUESTION)

    assert result == "Gemini is temporarily unavailable. Please try again shortly."
    assert generate.call_count == 3
    assert delay.call_args_list == [call(1), call(2)]
    client.file_search_stores.documents.list.assert_not_called()


def test_inventory_503_retries_inventory_without_regenerating(client, monkeypatch):
    delay = Mock()
    monkeypatch.setattr(assistant, "sleep", delay, raising=False)
    listing = client.file_search_stores.documents.list

    def interrupted_listing():
        yield document()
        raise provider_error(503)

    listing.side_effect = [interrupted_listing(), [document()]]

    assert ask_assistant(client, STORE, QUESTION) == ANSWER

    client.models.generate_content.assert_called_once()
    assert listing.call_args_list == [call(parent=STORE), call(parent=STORE)]
    delay.assert_called_once_with(1)


@pytest.mark.parametrize(
    ("code", "message"),
    [
        (401, "Gemini authentication failed. Check your API key."),
        (403, "Gemini denied access. Check your project and store permissions."),
        (429, "Gemini rate limit or quota reached. Try again later."),
        (400, "Gemini could not complete the request."),
    ],
)
@pytest.mark.parametrize("stage", ["generation", "inventory"])
def test_provider_errors_are_sanitized_and_not_retried(client, monkeypatch, code, message, stage):
    delay = Mock()
    monkeypatch.setattr(assistant, "sleep", delay, raising=False)
    operation = (client.models.generate_content if stage == "generation"
                 else client.file_search_stores.documents.list)
    operation.side_effect = provider_error(code)

    assert ask_assistant(client, STORE, QUESTION) == message

    operation.assert_called_once()
    delay.assert_not_called()


def test_transport_error_is_distinct_from_missing_evidence(client, monkeypatch):
    delay = Mock()
    monkeypatch.setattr(assistant, "sleep", delay, raising=False)
    client.models.generate_content.side_effect = httpx.ReadTimeout("private request URL")

    assert ask_assistant(client, STORE, QUESTION) == "Could not reach Gemini. Please try again shortly."

    client.models.generate_content.assert_called_once()
    delay.assert_not_called()


@pytest.mark.parametrize("contexts", [[], [{"title": "another document"}]])
def test_missing_or_unmapped_grounding_returns_limitation(client, contexts):
    client.models.generate_content.return_value = reply(ANSWER, *contexts)

    assert ask_assistant(client, STORE, QUESTION) == MISSING


def test_pending_documents_cannot_support_citations(client):
    client.file_search_stores.documents.list.return_value = [document(state="STATE_PENDING")]

    assert ask_assistant(client, STORE, QUESTION) == MISSING


def test_ambiguous_grounding_title_returns_limitation(client):
    client.file_search_stores.documents.list.return_value = [document(), document(name="duplicate")]

    assert ask_assistant(client, STORE, QUESTION) == MISSING


def test_exact_resource_reference_resolves_duplicate_display_names(client):
    client.file_search_stores.documents.list.return_value = [document(), document(name="duplicate")]
    client.models.generate_content.return_value = reply(ANSWER, {"uri": f"{STORE}/documents/youtube"})

    assert ask_assistant(client, STORE, QUESTION) == ANSWER


def test_fabricated_article_citation_returns_limitation(client):
    bad_url = "https://support.optisigns.com/hc/en-us/articles/999"
    client.models.generate_content.return_value = reply(
        f"{ANSWER}\nArticle URL: {bad_url}", {"title": DOC_TITLE},
    )

    assert ask_assistant(client, STORE, QUESTION) == MISSING


def test_verified_inline_guide_link_is_emitted_as_an_article_url_line(client):
    text = (
        "*   Open the YouTube app, paste the video URL, and save.\n\n"
        f"For details, see [How to Use YouTube with OptiSigns]({URL})."
    )
    client.models.generate_content.return_value = reply(text, {"title": DOC_TITLE})

    assert ask_assistant(client, STORE, QUESTION) == f"{text}\nArticle URL: {URL}"


def test_canonicalizes_grounded_short_inline_link_from_deployment_response(client):
    short = "https://support.optisigns.com/hc/en-us/articles/360051014713"
    text = (
        "* Open [OptiSigns](https://app.optisigns.com/) and add the YouTube app.\n"
        f"For more details, see [How to Use YouTube with OptiSigns]({short})."
    )
    client.models.generate_content.return_value = reply(text, *[{"title": DOC_TITLE}] * 3)

    assert ask_assistant(client, STORE, QUESTION) == f"{text.replace(short, URL)}\nArticle URL: {URL}"


def test_canonicalizes_grounded_short_article_url_line(client):
    short = "https://support.optisigns.com/hc/en-us/articles/360051014713"
    client.models.generate_content.return_value = reply(ANSWER.replace(URL, short), {"title": DOC_TITLE})

    assert ask_assistant(client, STORE, QUESTION) == ANSWER


@pytest.mark.parametrize("suffix", ["999", "360051014713-different-slug", "360051014713?from=chat"])
def test_rejects_noncanonical_links_other_than_exact_grounded_short_url(client, suffix):
    cited = f"https://support.optisigns.com/hc/en-us/articles/{suffix}"
    client.models.generate_content.return_value = reply(ANSWER.replace(URL, cited), {"title": DOC_TITLE})

    assert ask_assistant(client, STORE, QUESTION) == MISSING


def test_short_url_cannot_choose_between_two_grounded_canonical_urls(client):
    short = "https://support.optisigns.com/hc/en-us/articles/360051014713"
    client.file_search_stores.documents.list.return_value = [
        document(), document(short + "-another-title", title="other.md", name="other"),
    ]
    client.models.generate_content.return_value = reply(
        ANSWER.replace(URL, short), {"title": DOC_TITLE}, {"title": "other.md"},
    )

    assert ask_assistant(client, STORE, QUESTION) == MISSING


def test_unverified_inline_article_link_cannot_be_combined_with_a_verified_citation(client):
    unrelated = "https://support.optisigns.com/hc/en-us/articles/999"
    client.models.generate_content.return_value = reply(
        f"[Unverified article]({unrelated})\n{ANSWER}", {"title": DOC_TITLE},
    )

    assert ask_assistant(client, STORE, QUESTION) == MISSING


def test_overlong_answer_links_to_the_verified_article(client):
    detailed = "\n".join(f"{n}. Step {n}" for n in range(1, 7))
    client.models.generate_content.return_value = reply(
        f"{detailed}\nArticle URL: {URL}", {"title": DOC_TITLE},
    )

    result = ask_assistant(client, STORE, QUESTION)

    assert "Step" not in result
    assert result.splitlines()[-1] == f"Article URL: {URL}"


def test_at_most_three_verified_citation_lines(client):
    urls = [f"https://support.optisigns.com/hc/en-us/articles/{i}" for i in range(101, 105)]
    client.file_search_stores.documents.list.return_value = [
        document(url, title=f"guide-{i}", name=f"guide-{i}") for i, url in enumerate(urls)
    ]
    client.models.generate_content.return_value = reply(
        "Use the guides.\n" + "\n".join(f"Article URL: {url}" for url in urls),
        *[{"title": f"guide-{i}"} for i in range(4)],
    )

    result = ask_assistant(client, STORE, QUESTION)

    assert [line for line in result.splitlines() if line.startswith("Article URL:")] == [
        f"Article URL: {url}" for url in urls[:3]
    ]


def test_cli_answers_with_existing_store_and_skips_blank_input(monkeypatch, client, capsys):
    replies = iter(["  ", QUESTION, "/quit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(replies))
    monkeypatch.setattr(indexing, "load_gemini_config", lambda: indexing.GeminiConfig("test-key", STORE))
    monkeypatch.setattr(indexing, "open_gemini_client", lambda config: nullcontext(client))
    lookup = Mock(return_value=STORE)
    monkeypatch.setattr(indexing, "resolve_store", lookup)
    ask = Mock(return_value=ANSWER)
    monkeypatch.setattr(assistant, "ask_assistant", ask)

    assert assistant.main() == 0
    assert lookup.call_args.args[1].store_name == STORE
    ask.assert_called_once_with(client, STORE, QUESTION)
    assert ANSWER in capsys.readouterr().out


def test_cli_requires_configured_store_before_opening_client(monkeypatch, capsys):
    monkeypatch.setattr(indexing, "load_gemini_config", lambda: indexing.GeminiConfig("test-key"))
    open_client = Mock()
    monkeypatch.setattr(indexing, "open_gemini_client", open_client)

    assert assistant.main() == 1
    open_client.assert_not_called()
    assert "GEMINI_FILE_SEARCH_STORE" in capsys.readouterr().err
