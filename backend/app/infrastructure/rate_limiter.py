"""In-memory, fixed-window rate limiter.

Single-process only by design — sufficient for one Uvicorn worker. A
multi-worker or multi-replica deployment would need a shared store (e.g.
Redis) instead of this in-memory dict; noted as technical debt for Phase 7.
"""

import time
from threading import Lock


class RateLimiter:
    def __init__(self, requests_per_minute: int, window_seconds: int = 60):
        self._limit = requests_per_minute
        self._window_seconds = window_seconds
        self._buckets: dict[str, tuple[int, float]] = {}
        self._lock = Lock()

    def check(self, key: str) -> tuple[bool, int, float]:
        """Record one request for `key`. Returns (allowed, remaining, seconds_until_reset)."""
        now = time.time()
        with self._lock:
            count, window_start = self._buckets.get(key, (0, now))
            if now - window_start >= self._window_seconds:
                count, window_start = 0, now

            reset_in = self._window_seconds - (now - window_start)

            if count >= self._limit:
                self._buckets[key] = (count, window_start)
                return False, 0, reset_in

            count += 1
            self._buckets[key] = (count, window_start)
            return True, self._limit - count, reset_in
