import threading
import time
from collections import defaultdict, deque
from datetime import date

from app.core.config import settings
from app.core.dates import india_today


class LoginLimiter:
    """Counts login attempts per key (for example an email and IP address) in a time window.

    An attempt is counted *before* the password is checked, under a lock, so many
    requests sent at the same time can't get past the limit.

    Kept in memory, so it resets when the server restarts. Fine for one server;
    several servers would need a shared store such as Redis.
    """

    def __init__(self, max_failures: int, window_seconds: int = 15 * 60):
        self.max_failures = max_failures
        self.window_seconds = window_seconds
        self._attempts: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _recent(self, key: str) -> deque[float]:
        attempts = self._attempts[key]
        now = time.monotonic()
        while attempts and now - attempts[0] > self.window_seconds:
            attempts.popleft()
        return attempts

    def start_attempt(self, key: str) -> bool:
        """Count one attempt. Returns False (and counts nothing) if the key is blocked."""
        with self._lock:
            attempts = self._recent(key)
            if len(attempts) >= self.max_failures:
                return False
            attempts.append(time.monotonic())
            return True

    def cancel_attempt(self, key: str) -> None:
        """Remove the most recent attempt, for an attempt that turned out fine."""
        with self._lock:
            attempts = self._attempts.get(key)
            if attempts:
                attempts.pop()

    def reset(self, key: str) -> None:
        with self._lock:
            self._attempts.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._attempts.clear()


# Wrong passwords for one email from one IP address. Someone guessing your
# password from their own computer can't lock you out of yours.
account_limiter = LoginLimiter(max_failures=5)
# Wrong passwords from one IP address across all emails.
ip_limiter = LoginLimiter(max_failures=20)


def clear_login_limits() -> None:
    account_limiter.clear()
    ip_limiter.clear()


class DailyLimiter:
    """Allows each key (a user) a fixed number of actions per day, India time.

    In memory like the login limits, so it resets when the server restarts.
    """

    def __init__(self, limit_per_day: int):
        self.limit_per_day = limit_per_day
        self._day: date | None = None
        self._counts: dict[int, int] = defaultdict(int)
        self._lock = threading.Lock()

    def take(self, key: int) -> bool:
        with self._lock:
            today = india_today()
            if today != self._day:
                self._day = today
                self._counts.clear()
            if self._counts[key] >= self.limit_per_day:
                return False
            self._counts[key] += 1
            return True

    def clear(self) -> None:
        with self._lock:
            self._counts.clear()


# Gemini requests (finding requirements, asking questions) per user per day,
# so one account can't use up the whole Gemini quota.
ai_limiter = DailyLimiter(settings.ai_daily_limit)
