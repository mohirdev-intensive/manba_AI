from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_the_released_version():
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    expected = Path("VERSION").read_text(encoding="utf-8").strip()
    assert response.json() == {"status": "ok", "version": expected}
