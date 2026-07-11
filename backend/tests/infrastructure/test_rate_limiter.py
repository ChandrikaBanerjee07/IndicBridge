from app.infrastructure.rate_limiter import RateLimiter


def test_allows_requests_under_the_limit():
    limiter = RateLimiter(requests_per_minute=3)
    for _ in range(3):
        allowed, remaining, _ = limiter.check("client-a")
        assert allowed is True
    assert remaining == 0


def test_blocks_requests_over_the_limit():
    limiter = RateLimiter(requests_per_minute=2)
    limiter.check("client-a")
    limiter.check("client-a")
    allowed, remaining, reset_in = limiter.check("client-a")
    assert allowed is False
    assert remaining == 0
    assert reset_in > 0


def test_tracks_separate_clients_independently():
    limiter = RateLimiter(requests_per_minute=1)
    allowed_a, _, _ = limiter.check("client-a")
    allowed_b, _, _ = limiter.check("client-b")
    assert allowed_a is True
    assert allowed_b is True


def test_window_resets_after_expiry(monkeypatch):
    limiter = RateLimiter(requests_per_minute=1, window_seconds=1)
    limiter.check("client-a")
    blocked, _, _ = limiter.check("client-a")
    assert blocked is False

    import time as time_module

    real_time = time_module.time
    monkeypatch.setattr(time_module, "time", lambda: real_time() + 2)

    allowed_after_reset, _, _ = limiter.check("client-a")
    assert allowed_after_reset is True
