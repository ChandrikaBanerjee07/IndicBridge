"""Pydantic response contract for the analytics endpoint."""

from pydantic import BaseModel


class AnalyticsSummaryResponse(BaseModel):
    total_translations: int
    cache_hits: int
    cache_hit_ratio: float
    average_response_time_ms: float
    language_pair_counts: dict[str, int]
    most_used_language_pair: str | None
    daily_activity: dict[str, int]
    error_count: int
    uptime_seconds: float

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "total_translations": 42,
                    "cache_hits": 11,
                    "cache_hit_ratio": 0.262,
                    "average_response_time_ms": 843.2,
                    "language_pair_counts": {"bn->ta": 20, "en->hi": 22},
                    "most_used_language_pair": "en->hi",
                    "daily_activity": {"2026-07-10": 42},
                    "error_count": 0,
                    "uptime_seconds": 1523.4,
                }
            ]
        }
    }
