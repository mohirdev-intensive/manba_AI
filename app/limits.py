"""Protect the public endpoint. Counters live in memory and reset when the server restarts."""
import ipaddress
import time
from collections import defaultdict, deque
from collections.abc import Callable
from datetime import UTC, date, datetime
from threading import Lock

MAX_TRACKED_CLIENTS = 10_000


def client_key(address: str) -> str:
    """One visitor, one counter. An IPv6 user owns a whole /64 network, so count that."""
    try:
        ip = ipaddress.ip_address(address.strip())
    except ValueError:
        return "unknown"  # shared by all such visitors: the safe side
    if ip.version == 6:
        return str(ip.ipv4_mapped or ipaddress.ip_network((ip, 64), strict=False))
    return str(ip)


class RateLimiter:
    """At most `limit` calls per client in any `window` seconds."""

    def __init__(self, limit: int, window: float = 60, clock: Callable[[], float] = time.monotonic):
        self._limit, self._window, self._clock = limit, window, clock
        self._calls: defaultdict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def allow(self, client: str) -> bool:
        now = self._clock()
        with self._lock:
            if len(self._calls) > MAX_TRACKED_CLIENTS:
                self._forget_idle(now)
            calls = self._calls[client]
            while calls and calls[0] <= now - self._window:
                calls.popleft()
            if len(calls) >= self._limit:
                return False
            calls.append(now)
            return True

    def _forget_idle(self, now: float) -> None:
        for client in [c for c, calls in self._calls.items() if calls[-1] <= now - self._window]:
            del self._calls[client]


class DailyBudget:
    """Stops calling the model once the day's money is spent (UTC days)."""

    def __init__(self, limit_usd: float, today: Callable[[], date] = lambda: datetime.now(UTC).date()):
        self._limit, self._today = limit_usd, today
        self._day, self._spent = today(), 0.0
        self._lock = Lock()

    def available(self) -> bool:
        with self._lock:
            self._start_new_day()
            return self._spent < self._limit

    def spend(self, usd: float) -> None:
        with self._lock:
            self._start_new_day()
            self._spent += usd

    def _start_new_day(self) -> None:
        if self._day != self._today():
            self._day, self._spent = self._today(), 0.0
