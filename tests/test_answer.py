"""These tests use a fake model, so they need no key and cost nothing."""
import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.answer import NOT_FOUND
from app.language import foreign_words, is_clean, language_of
from app.llm import Gemini, LLMError, Usage
from app.main import app, index, model_or_503

FEE = next(i for i, p in enumerate(index.passages) if p.id == "02-tariflar#1.2")


class FakeModel:
    def __init__(self, reply=None, error=None):
        self.reply, self.error = reply, error

    def embed_query(self, question):
        return index._vectors[FEE]  # the search finds the fee clause first

    def generate_json(self, instructions, content, schema):
        self.content = content
        if self.error:
            raise self.error
        return self.reply, Usage(10, 5)


@pytest.fixture
def ask():
    def send(reply=None, question="Kreditni erta yopsa bo'ladimi?", error=None):
        app.dependency_overrides[model_or_503] = lambda: FakeModel(reply, error)
        return TestClient(app).post("/api/ask", json={"question": question})

    yield send
    app.dependency_overrides.clear()


def reply(status, *sources, answer="Javob."):
    return {"status": status, "answer": answer, "sources": list(sources)}


def test_an_answer_carries_the_full_source(ask):
    body = ask(reply("answered", "02-tariflar#1.2")).json()

    assert body["status"] == "answered"
    assert body["sources"][0]["clause"] == "1.2"
    assert "1%" in body["sources"][0]["text"]


def test_an_invented_source_is_dropped(ask):
    body = ask(reply("answered", "02-tariflar#1.2", "99-yoq#9.9")).json()
    assert [s["id"] for s in body["sources"]] == ["02-tariflar#1.2"]


def test_an_answer_with_only_invented_sources_becomes_not_found(ask):
    body = ask(reply("answered", "99-yoq#9.9", answer="Ishonchli yolg'on.")).json()
    assert body == {"status": "not_found", "answer": NOT_FOUND["uz"], "sources": []}


def test_a_conflict_needs_both_sides(ask):
    assert ask(reply("conflict", "02-tariflar#1.2")).json()["status"] == "not_found"


def test_not_found_is_said_in_the_language_of_the_question(ask):
    body = ask(reply("not_found", answer="taxmin"), question="Какой срок ипотеки?").json()
    assert body["answer"] == NOT_FOUND["ru"]


@pytest.mark.parametrize(
    ("question", "language"),
    [
        ("Karta necha pul?", "uz"),
        ("Kreditni erta yopsam bo'ladimi", "uz"),
        ("Ipoteka", "uz"),
        ("Сколько стоит карта?", "ru"),
        ("Карта қанча туради?", "uz"),
        ("How much does a card cost?", "en"),
        ("Is there a fee?", "en"),
    ],
)
def test_the_answer_language_follows_the_question(question, language):
    assert language_of(question) == language


def test_words_in_the_wrong_script_are_found():
    title = "Лимиты по картам"
    assert foreign_words("Limit 8 000 000 сумов в день.", "uz", []) == ["сумов", "день"]
    assert foreign_words("Срок 30 kun, стоимость 25 000 so'm.", "ru", []) == ["kun", "so'm"]
    assert foreign_words(f"{title} hujjatida SMS haqida yozilgan.", "uz", [title]) == []
    assert foreign_words("SMS от Namuna Bank с PIN-кодом", "ru", []) == []
    assert not is_clean("Karta ochish 25 000 so'm turadi va bepul emas.", "en", [])
    assert is_clean("Opening a card costs 25 000 so'm.", "en", [])


class TwoReplies(FakeModel):
    def __init__(self, *replies):
        super().__init__()
        self.replies = list(replies)

    def generate_json(self, instructions, content, schema):
        answer = self.replies.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer, Usage(10, 5)


MIXED = "Limit 8 000 000 сумов в день."


@pytest.mark.parametrize(
    ("second", "shown"),
    [
        (reply("answered", "02-tariflar#1.2", answer="Kuniga 8 000 000 so'm."), "Kuniga 8 000 000 so'm."),
        (reply("answered", "02-tariflar#1.2", answer="Yana сумов."), MIXED),
        (reply("not_found"), MIXED),
        (LLMError("HTTP 503"), MIXED),
    ],
)
def test_a_mixed_answer_is_written_once_more(second, shown):
    model = TwoReplies(reply("answered", "02-tariflar#1.2", answer=MIXED), second)
    app.dependency_overrides[model_or_503] = lambda: model
    try:
        body = TestClient(app).post("/api/ask", json={"question": "Bir kunlik limit qancha?"}).json()
    finally:
        app.dependency_overrides.clear()
    assert body["answer"] == shown and body["status"] == "answered"
    assert model.replies == []


def test_both_tries_are_paid():
    total = Usage(10, 5) + Usage(20, 5, failed_cost=0.01)
    assert (total.input_tokens, total.output_tokens) == (30, 10)
    assert total.cost > 0.01


@pytest.mark.parametrize("question", ["", "  a ", "x" * 501])
def test_bad_questions_are_rejected_before_the_model_is_called(ask, question):
    assert ask(reply("answered"), question=question).status_code == 422


def test_a_provider_failure_does_not_leak_details(ask):
    response = ask(error=LLMError("HTTP 429 internal detail"))
    assert response.status_code == 503
    assert "429" not in response.text


def test_the_provider_error_never_contains_the_key():
    limit = httpx.MockTransport(lambda request: httpx.Response(429, text="secret-key"))
    with pytest.raises(LLMError) as caught:
        Gemini("secret-key", transport=limit).embed_query("savol")
    assert "secret-key" not in str(caught.value)
    assert "429" in str(caught.value)


def test_embeddings_are_normalised():
    ok = httpx.MockTransport(
        lambda request: httpx.Response(200, json={"embeddings": [{"values": [3.0, 4.0]}]})
    )
    vector = Gemini("k", transport=ok).embed_query("savol")
    assert np.allclose(vector, [0.6, 0.8])
