"""In-memory analytics tracker for translation requests (Module 4).

Deliberately simple and honest: counters live in process memory and reset on
restart. There's no persistent analytics store yet — that's what Phase 5
(persistence) is for. This gives real, live numbers for the current
process's lifetime rather than fabricated historical data. `translator.py`
calls into this directly (a real dependency, not an event bus) since that's
proportionate for a project this size — an observer/event-bus layer would be
over-engineering for one consumer.
"""

import threading
import time
from collections import Counter
from datetime import datetime, timezone

_MAX_LATENCY_SAMPLES = 1000  # bounds memory; oldest samples are dropped


class AnalyticsTracker:
    """Thread-safe, process-wide singleton."""

    _instance: "AnalyticsTracker | None" = None
    _instance_lock = threading.Lock()

    def __new__(cls) -> "AnalyticsTracker":
        with cls._instance_lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._lock = threading.Lock()
                instance._started_at = time.time()
                instance._total_requests = 0
                instance._cache_hits = 0
                instance._error_count = 0
                instance._latencies_ms = []
                instance._language_pair_counts = Counter()
                instance._daily_counts = Counter()
                cls._instance = instance
            return cls._instance

    def record_translation(self, source_lang: str, target_lang: str, latency_ms: float, cache_hit: bool) -> None:
        with self._lock:
            self._total_requests += 1
            if cache_hit:
                self._cache_hits += 1
            self._latencies_ms.append(latency_ms)
            if len(self._latencies_ms) > _MAX_LATENCY_SAMPLES:
                self._latencies_ms = self._latencies_ms[-_MAX_LATENCY_SAMPLES:]
            self._language_pair_counts[f"{source_lang}->{target_lang}"] += 1
            day_key = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            self._daily_counts[day_key] += 1

    def record_error(self) -> None:
        with self._lock:
            self._error_count += 1

    def get_summary(self) -> dict:
        with self._lock:
            total = self._total_requests
            cache_hit_ratio = (self._cache_hits / total) if total else 0.0
            average_latency_ms = (sum(self._latencies_ms) / len(self._latencies_ms)) if self._latencies_ms else 0.0
            most_common = self._language_pair_counts.most_common(1)

            return {
                "total_translations": total,
                "cache_hits": self._cache_hits,
                "cache_hit_ratio": round(cache_hit_ratio, 4),
                "average_response_time_ms": round(average_latency_ms, 2),
                "language_pair_counts": dict(self._language_pair_counts),
                "most_used_language_pair": most_common[0][0] if most_common else None,
                "daily_activity": dict(self._daily_counts),
                "error_count": self._error_count,
                "uptime_seconds": round(time.time() - self._started_at, 1),
            }

    def reset(self) -> None:
        with self._lock:
            self._started_at = time.time()
            self._total_requests = 0
            self._cache_hits = 0
            self._error_count = 0
            self._latencies_ms = []
            self._language_pair_counts = Counter()
            self._daily_counts = Counter()


def get_analytics_tracker() -> AnalyticsTracker:
    return AnalyticsTracker()
