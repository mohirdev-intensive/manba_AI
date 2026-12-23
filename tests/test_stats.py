from datetime import date

from fastapi.testclient import TestClient

from app import main
from app.llm import Usage
from app.stats import DailyStats

CARD = [p for p in main.passages if p.document_id == "06-debet-karta"]


def test_a_question_counts_once_per_document_and_once_per_clause():
    stats = DailyStats()
    stats.record("answered", [CARD[0], CARD[1]])
    stats.record("answered", [CARD[0]])
    stats.record("not_found", [])
    summary = stats.summary()
    assert summary["total"] == 3
    assert summary["statuses"] == {"answered": 2, "not_found": 1}
    assert [d["count"] for d in summary["documents"]] == [2]
    assert [(c["clause"], c["count"]) for c in summary["clauses"]] == [("1.1", 2), ("1.2", 1)]


def test_a_new_day_starts_from_zero():
    today = [date(2026, 12, 24)]
    stats = DailyStats(today=lambda: today[0])
    stats.record("answered", [CARD[0]])
    today[0] = date(2026, 12, 25)
    assert stats.summary() == {
        "date": "2026-12-25", "total": 0, "statuses": {}, "documents": [], "clauses": [],
    }


def test_an_answer_is_counted_without_keeping_the_question():
    class Model:
        def embed_query(self, question):
            return main.index._vectors[0]

        def generate_json(self, instructions, content, schema):
            return {"status": "not_found", "answer": "", "sources": []}, Usage(1, 1)

    main.app.dependency_overrides[main.model_or_503] = Model
    try:
        client = TestClient(main.app)
        client.post("/api/ask", json={"question": "Maxfiy savol matni?"})
        response = client.get("/api/stats")
    finally:
        main.app.dependency_overrides.clear()
    assert response.json()["total"] == 1
    assert "Maxfiy" not in response.text
