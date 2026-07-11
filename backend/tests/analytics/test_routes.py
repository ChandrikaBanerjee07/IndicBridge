from fastapi.testclient import TestClient

from app.analytics.tracker import get_analytics_tracker
from app.main import create_app


def test_analytics_summary_reflects_tracked_events():
    get_analytics_tracker().reset()
    get_analytics_tracker().record_translation("en", "hi", 250.0, cache_hit=False)

    with TestClient(create_app()) as client:
        response = client.get("/api/v1/analytics/summary")

    assert response.status_code == 200
    body = response.json()
    assert body["total_translations"] == 1
    assert body["language_pair_counts"] == {"en->hi": 1}
