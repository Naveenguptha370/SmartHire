"""Unit tests for TokenBucketRateLimiter and SlidingWindowRateLimiter."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import RateLimitError
from smarthire_enterprise.services.security.rate_limiter import (
    SlidingWindowRateLimiter,
    TokenBucketRateLimiter,
)


def test_token_bucket_and_sliding_window() -> None:
    tb = TokenBucketRateLimiter(capacity=2, refill_rate_per_second=1.0)
    assert tb.enforce("ip:1", now=0.0).remaining == 1
    assert tb.enforce("ip:1", now=0.0).remaining == 0
    with pytest.raises(RateLimitError):
        tb.enforce("ip:1", now=0.0)
    # After 1.5s, 1.5 tokens refilled -> allowed
    assert tb.enforce("ip:1", now=1.5).allowed is True

    sw = SlidingWindowRateLimiter(max_requests=2, window_seconds=10)
    assert sw.check("t:1", now=100.0).allowed is True
    assert sw.check("t:1", now=101.0).allowed is True
    assert sw.check("t:1", now=102.0).allowed is False
    assert sw.check("t:1", now=111.0).allowed is True
