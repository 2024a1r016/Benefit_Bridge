"""Simple in-memory sliding-window rate limiter.

Limits: it lives in one process's memory, so it resets when the server
restarts and is not shared between several server processes. That is fine
for a college project; a production system would use Redis.
"""
import math
import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, status


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window = window_seconds
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, now: float | None = None) -> int | None:
        """Return None if the request is allowed, else seconds to wait."""
        now = time.monotonic() if now is None else now
        with self._lock:
            if len(self._hits) > 5000:
                self._sweep(now)
            queue = self._hits[key]
            cutoff = now - self.window
            while queue and queue[0] <= cutoff:
                queue.popleft()
            if len(queue) >= self.max_requests:
                return max(1, math.ceil(queue[0] + self.window - now))
            queue.append(now)
            return None

    def _sweep(self, now: float) -> None:
        """Drop keys with no recent requests so memory cannot grow forever."""
        cutoff = now - self.window
        for key in [k for k, q in self._hits.items() if not q or q[-1] <= cutoff]:
            del self._hits[key]


def enforce(limiter: RateLimiter, key: str) -> None:
    retry_after = limiter.check(key)
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many requests. Please try again in {retry_after} seconds.",
            headers={"Retry-After": str(retry_after)},
        )
