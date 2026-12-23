"""Counts which documents and clauses are asked about today. The questions themselves are never stored."""
from collections import Counter
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta, timezone
from threading import Lock

from app.chunking import Passage

UZBEKISTAN = timezone(timedelta(hours=5))


def today_in_uzbekistan() -> date:
    return datetime.now(UTC).astimezone(UZBEKISTAN).date()


class DailyStats:
    """Lives in memory: a new day or a server restart starts it from zero."""

    def __init__(self, today: Callable[[], date] = today_in_uzbekistan):
        self._today = today
        self._lock = Lock()
        self._reset()

    def record(self, status: str, sources: list[Passage]) -> None:
        with self._lock:
            self._start_new_day()
            self._statuses[status] += 1
            # A question counts once per document, even when it cites two of its clauses.
            self._documents.update({p.document_id: p.document_title for p in sources}.items())
            self._clauses.update({p.id: p for p in sources}.values())

    def summary(self, limit: int = 5) -> dict:
        with self._lock:
            self._start_new_day()
            return {
                "date": self._day.isoformat(),
                "total": self._statuses.total(),
                "statuses": dict(self._statuses),
                "documents": [
                    {"id": id, "title": title, "count": count}
                    for (id, title), count in self._documents.most_common(limit)
                ],
                "clauses": [
                    {
                        "document_id": p.document_id,
                        "document": p.document_title,
                        "clause": p.clause,
                        "text": p.text,
                        "count": count,
                    }
                    for p, count in self._clauses.most_common(limit)
                ],
            }

    def _start_new_day(self) -> None:
        if self._day != self._today():
            self._reset()

    def _reset(self) -> None:
        self._day = self._today()
        self._statuses: Counter[str] = Counter()
        self._documents: Counter[tuple[str, str]] = Counter()
        self._clauses: Counter[Passage] = Counter()
