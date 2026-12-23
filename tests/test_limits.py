from datetime import date

import pytest
from fastapi.testclient import TestClient

from app import main
from app.config import Settings
from app.limits import DailyBudget, RateLimiter, client_key
from app.llm import LLMError, Usage


class CountingModel:
    calls = 0

    def embed_query(self, question):
        return main.index._vectors[0]

    def generate_json(self, instructions, content, schema):
        self.calls += 1
        return {"status": "not_found", "answer": "", "sources": []}, Usage(1000, 100)


@pytest.fixture
def model():
    model = CountingModel()
    main.app.dependency_overrides[main.model_or_503] = lambda: model
    yield model
    main.app.dependency_overrides.clear()


def ask(**headers):
    return TestClient(main.app).post("/api/ask", json={"question": "Savol?"}, headers=headers)


def test_a_client_is_limited_and_others_are_not():
    now = [0.0]
    limiter = RateLimiter(2, window=60, clock=lambda: now[0])
    assert [limiter.allow("a") for _ in range(3)] == [True, True, False]
    assert limiter.allow("b")
    now[0] = 61
    assert limiter.allow("a")


def test_the_budget_stops_at_the_limit_and_restarts_next_day():
    today = [date(2026, 12, 24)]
    budget = DailyBudget(0.01, today=lambda: today[0])
    budget.spend(0.01)
    assert not budget.available()
    today[0] = date(2026, 12, 25)
    assert budget.available()


def test_the_eleventh_question_in_a_minute_is_refused(model):
    assert [ask().status_code for _ in range(11)] == [200] * 10 + [429]
    assert model.calls == 10


def test_the_model_is_not_called_when_the_budget_is_spent(model, monkeypatch):
    monkeypatch.setattr(main, "budget", DailyBudget(0.0005))
    assert [ask().status_code for _ in range(2)] == [200, 503]
    assert model.calls == 1


def test_a_wrong_code_never_reaches_the_model(model, monkeypatch):
    monkeypatch.setattr(main, "settings", Settings(access_code="to'g'ri-kod"))
    client = TestClient(main.app)
    assert ask().status_code == 401
    assert ask(**{"X-Access-Code": "xato"}).status_code == 401
    assert client.get("/api/collection").json()["code_required"] is True
    assert "to'g'ri-kod" not in client.get("/api/collection").text
    assert ask(**{"X-Access-Code": "to'g'ri-kod"}).status_code == 200
    assert model.calls == 1


def test_guessing_the_code_is_rate_limited(monkeypatch):
    monkeypatch.setattr(main, "settings", Settings(access_code="kod"))
    client = TestClient(main.app)
    codes = [client.post("/api/access", headers={"X-Access-Code": str(i)}).status_code for i in range(11)]
    assert codes == [401] * 10 + [429]


def test_a_forged_ip_header_is_ignored_unless_configured(model):
    codes = [ask(**{"X-Forwarded-For": f"10.0.0.{i}"}).status_code for i in range(11)]
    assert codes[-1] == 429


def test_a_huge_body_is_refused(model):
    response = TestClient(main.app).post("/api/ask", json={"question": "x" * 20_000})
    assert response.status_code == 413


def test_a_document_can_be_opened_and_unknown_ids_are_404():
    client = TestClient(main.app)
    assert client.get("/api/documents/02-tariflar").json()["clauses"][1]["clause"] == "1.2"
    assert client.get("/api/documents/..%2F..%2F.env").status_code == 404


def test_the_page_has_a_strict_content_policy():
    headers = TestClient(main.app).get("/").headers
    assert "default-src 'self'" in headers["content-security-policy"]


def test_one_ipv6_network_is_one_visitor():
    assert client_key("2001:db8:1:2::1") == client_key("2001:db8:1:2:ffff::9")
    assert client_key("2001:db8:1:2::1") != client_key("2001:db8:1:3::1")
    assert client_key("::ffff:203.0.113.7") == client_key("203.0.113.7")
    assert client_key("1.1.1.1, 203.0.113.7") == client_key("") == "unknown"


def test_the_configured_header_separates_visitors(model, monkeypatch):
    monkeypatch.setattr(main, "settings", Settings(client_ip_header="CF-Connecting-IP"))
    codes = [ask(**{"CF-Connecting-IP": "203.0.113.7"}).status_code for _ in range(11)]
    assert codes[-1] == 429
    assert ask(**{"CF-Connecting-IP": "203.0.113.8"}).status_code == 200


def test_too_many_questions_at_once_are_refused_and_the_place_is_given_back(model):
    for _ in range(main.MAX_QUESTIONS_AT_ONCE):
        assert main.asking.acquire(blocking=False)
    try:
        assert ask().status_code == 503
    finally:
        main.asking.release(main.MAX_QUESTIONS_AT_ONCE)
    assert [ask().status_code for _ in range(6)] == [200] * 6


def test_a_failed_question_costs_what_was_billed_and_frees_its_place(monkeypatch):
    class Failing(CountingModel):
        def generate_json(self, instructions, content, schema):
            raise LLMError("broken", cost=0.02)

    monkeypatch.setitem(main.app.dependency_overrides, main.model_or_503, Failing)
    monkeypatch.setattr(main, "budget", DailyBudget(0.13))
    assert [ask().status_code for _ in range(8)] == [503] * 8
    assert not main.budget.available()
    assert main.asking.acquire(blocking=False)
    main.asking.release()


def test_a_chunked_body_cannot_hide_behind_a_small_length(model):
    headers = {"Content-Length": "10", "Transfer-Encoding": "chunked", "Content-Type": "application/json"}
    response = TestClient(main.app).post("/api/ask", content=b"{}", headers=headers)
    assert response.status_code == 413


def test_invalid_input_is_refused_without_repeating_it(model):
    for body in (b'{"question": NaN}', b'{"question": "abc\\ud800"}', b'{"question": "x"}'):
        response = TestClient(main.app).post(
            "/api/ask", content=body, headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
        assert "abc" not in response.text
