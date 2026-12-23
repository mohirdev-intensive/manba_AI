import httpx
import pytest

from app import llm
from app.llm import WORST_CASE_USD, Gemini, LLMError


def gemini(handler):
    return Gemini("test-key", httpx.MockTransport(handler))


def reply(text, output_tokens=100):
    return httpx.Response(200, json={
        "candidates": [{"content": {"parts": [{"text": text}]}}],
        "usageMetadata": {"promptTokenCount": 0, "candidatesTokenCount": output_tokens},
    })


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setattr(llm.time, "sleep", lambda seconds: None)


def test_the_answer_length_is_capped():
    sent = []

    def handler(request):
        sent.append(request.read().decode())
        return reply("{}")

    gemini(handler).generate_json("", "", {})
    assert '"maxOutputTokens":2000' in sent[0].replace(" ", "")


@pytest.mark.parametrize("text", ['{"status": "answ', "[1, 2]", "null"])
def test_an_unusable_answer_is_still_paid_for(text):
    with pytest.raises(LLMError) as failure:
        gemini(lambda request: reply(text, output_tokens=1000)).generate_json("", "", {})
    assert failure.value.cost == pytest.approx(0.0025)


@pytest.mark.parametrize("body", ["not json", "[]", "{}"])
def test_strange_provider_replies_become_a_clean_error(body):
    with pytest.raises(LLMError):
        gemini(lambda request: httpx.Response(200, text=body)).embed_query("Savol?")


def test_a_short_outage_is_retried():
    replies = [httpx.Response(503), httpx.Response(503), reply("{}")]
    assert gemini(lambda request: replies.pop(0)).generate_json("", "", {})[0] == {}


def test_a_timeout_is_not_repeated_and_counts_as_billed():
    calls = []

    def slow(request):
        calls.append(1)
        raise httpx.ReadTimeout("slow")

    with pytest.raises(LLMError) as failure:
        gemini(slow).generate_json("", "", {})
    assert failure.value.cost == WORST_CASE_USD
    assert len(calls) == 1


def test_a_refused_request_costs_nothing():
    with pytest.raises(LLMError) as failure:
        gemini(lambda request: httpx.Response(429)).generate_json("", "", {})
    assert failure.value.cost == 0
