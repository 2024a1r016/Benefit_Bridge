from app.core.rate_limit import RateLimiter


def test_allows_up_to_limit_then_blocks():
    rl = RateLimiter(max_requests=3, window_seconds=60)
    assert rl.check("a", now=0) is None
    assert rl.check("a", now=1) is None
    assert rl.check("a", now=2) is None
    assert rl.check("a", now=3) is not None


def test_different_keys_are_independent():
    rl = RateLimiter(max_requests=1, window_seconds=60)
    assert rl.check("a", now=0) is None
    assert rl.check("b", now=0) is None
    assert rl.check("a", now=1) is not None


def test_window_expires_and_allows_again():
    rl = RateLimiter(max_requests=1, window_seconds=60)
    assert rl.check("a", now=0) is None
    assert rl.check("a", now=30) is not None
    assert rl.check("a", now=61) is None


def test_retry_after_is_at_least_one_second():
    rl = RateLimiter(max_requests=1, window_seconds=60)
    rl.check("a", now=0)
    wait = rl.check("a", now=59.9)
    assert wait is not None and wait >= 1
