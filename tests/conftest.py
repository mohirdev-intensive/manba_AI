import pytest

from app import main
from app.config import Settings
from app.limits import DailyBudget, RateLimiter
from app.stats import DailyStats
from app.uploads import UploadStore


@pytest.fixture(autouse=True)
def fresh_server(monkeypatch):
    """Tests do not depend on the developer's .env or on each other's counters."""
    monkeypatch.setattr(main, "settings", Settings())
    monkeypatch.setattr(main, "per_client", RateLimiter(10))
    monkeypatch.setattr(main, "uploads_per_client", RateLimiter(30))
    monkeypatch.setattr(main, "reads_per_client", RateLimiter(60))
    monkeypatch.setattr(main, "everyone", RateLimiter(60))
    monkeypatch.setattr(main, "budget", DailyBudget(0.30))
    monkeypatch.setattr(main, "stats", DailyStats())
    monkeypatch.setattr(main, "uploads", UploadStore())  # never the database from .env
