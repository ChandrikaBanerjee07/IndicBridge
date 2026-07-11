from app.analytics.tracker import AnalyticsTracker, get_analytics_tracker


def test_tracker_is_a_singleton():
    assert get_analytics_tracker() is get_analytics_tracker()
    assert get_analytics_tracker() is AnalyticsTracker()


def test_record_translation_updates_counts_and_ratio():
    tracker = get_analytics_tracker()
    tracker.reset()

    tracker.record_translation("en", "hi", 500.0, cache_hit=False)
    tracker.record_translation("en", "hi", 0.0, cache_hit=True)

    summary = tracker.get_summary()
    assert summary["total_translations"] == 2
    assert summary["cache_hits"] == 1
    assert summary["cache_hit_ratio"] == 0.5
    assert summary["language_pair_counts"] == {"en->hi": 2}
    assert summary["most_used_language_pair"] == "en->hi"


def test_average_response_time_only_counts_recorded_latencies():
    tracker = get_analytics_tracker()
    tracker.reset()

    tracker.record_translation("bn", "ta", 100.0, cache_hit=False)
    tracker.record_translation("bn", "ta", 300.0, cache_hit=False)

    summary = tracker.get_summary()
    assert summary["average_response_time_ms"] == 200.0


def test_record_error_increments_error_count():
    tracker = get_analytics_tracker()
    tracker.reset()

    tracker.record_error()
    tracker.record_error()

    assert tracker.get_summary()["error_count"] == 2


def test_reset_clears_all_counters():
    tracker = get_analytics_tracker()
    tracker.record_translation("en", "ta", 50.0, cache_hit=False)
    tracker.record_error()

    tracker.reset()

    summary = tracker.get_summary()
    assert summary["total_translations"] == 0
    assert summary["error_count"] == 0
    assert summary["language_pair_counts"] == {}
    assert summary["most_used_language_pair"] is None


def test_most_used_language_pair_picks_the_highest_count():
    tracker = get_analytics_tracker()
    tracker.reset()

    tracker.record_translation("en", "hi", 100.0, cache_hit=False)
    tracker.record_translation("bn", "ta", 100.0, cache_hit=False)
    tracker.record_translation("bn", "ta", 100.0, cache_hit=False)

    assert tracker.get_summary()["most_used_language_pair"] == "bn->ta"
