"""Thread-safe token-bucket and sliding-window rate limiters."""

from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass

from smarthire_enterprise.core.exceptions import RateLimitError


@dataclass(frozen=True, slots=True)
class RateLimitDecision:
    """Outcome of a rate-limit quota check."""

    allowed: bool
    remaining: int
    limit: int
    retry_after_seconds: float


class TokenBucketRateLimiter:
    """Thread-safe token bucket rate limiter supporting burst + sustained refill."""

    def __init__(self, capacity: int = 60, refill_rate_per_second: float = 1.0) -> None:
        self._capacity = capacity
        self._refill_rate = refill_rate_per_second
        self._buckets: dict[str, tuple[float, float]] = {}  # key -> (tokens, last_ts)
        self._lock = threading.Lock()

    def check(self, key: str, *, cost: float = 1.0, now: float | None = None) -> RateLimitDecision:
        """Consume `cost` tokens for `key` if available."""
        ts = now if now is not None else time.monotonic()
        with self._lock:
            tokens, last_ts = self._buckets.get(key, (float(self._capacity), ts))
            elapsed = max(0.0, ts - last_ts)
            tokens = min(float(self._capacity), tokens + elapsed * self._refill_rate)
            if tokens >= cost:
                tokens -= cost
                self._buckets[key] = (tokens, ts)
                return RateLimitDecision(
                    allowed=True,
                    remaining=int(tokens),
                    limit=self._capacity,
                    retry_after_seconds=0.0,
                )
            self._buckets[key] = (tokens, ts)
            needed = cost - tokens
            retry = round(needed / max(0.001, self._refill_rate), 2)
            return RateLimitDecision(
                allowed=False,
                remaining=0,
                limit=self._capacity,
                retry_after_seconds=retry,
            )

    def enforce(self, key: str, *, cost: float = 1.0, now: float | None = None) -> RateLimitDecision:
        """Check quota and raise RateLimitError if exceeded."""
        dec = self.check(key, cost=cost, now=now)
        if not dec.allowed:
            raise RateLimitError(
                f"Rate limit exceeded for {key}. Retry after {dec.retry_after_seconds}s"
            )
        return dec


class SlidingWindowRateLimiter:
    """Exact sliding-window request counter per key."""

    def __init__(self, max_requests: int = 100, window_seconds: int = 60) -> None:
        self._max_requests = max_requests
        self._window = window_seconds
        self._events: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str, *, now: float | None = None) -> RateLimitDecision:
        """Record a request timestamp if within the sliding window quota."""
        ts = now if now is not None else time.monotonic()
        cutoff = ts - self._window
        with self._lock:
            q = self._events.setdefault(key, deque())
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) < self._max_requests:
                q.append(ts)
                return RateLimitDecision(
                    allowed=True,
                    remaining=self._max_requests - len(q),
                    limit=self._max_requests,
                    retry_after_seconds=0.0,
                )
            retry = round(max(0.01, (q[0] + self._window) - ts), 2)
            return RateLimitDecision(
                allowed=False,
                remaining=0,
                limit=self._max_requests,
                retry_after_seconds=retry,
            )
