"""Analytics endpoint: live, in-memory counters for the current server process.

See app/analytics/tracker.py's module docstring for why this is in-memory
(resets on restart) rather than a persisted store.
"""

from fastapi import APIRouter

from app.analytics.schemas import AnalyticsSummaryResponse
from app.analytics.tracker import get_analytics_tracker

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=AnalyticsSummaryResponse, summary="Live translation analytics for this process")
async def get_analytics_summary() -> AnalyticsSummaryResponse:
    summary = get_analytics_tracker().get_summary()
    return AnalyticsSummaryResponse(**summary)
