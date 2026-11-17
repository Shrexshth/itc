"""
Rate Limiting Middleware and Utilities per Section 11.5 of MASTER.md.
"""

import time
from typing import Dict, List

from app.core.errors import RateLimitExceededError


class InMemoryRateLimiter:
    """Simple sliding-window rate limiter for development and local testing."""

    def __init__(self) -> None:
        self._requests: Dict[str, List[float]] = {}

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        now = time.time()
        window_start = now - window_seconds
        timestamps = self._requests.get(key, [])
        valid_timestamps = [ts for ts in timestamps if ts > window_start]

        if len(valid_timestamps) >= max_requests:
            retry_after = int(window_seconds - (now - valid_timestamps[0]))
            raise RateLimitExceededError(
                f"Rate limit exceeded: max {max_requests} per {window_seconds}s.",
                retry_after=max(retry_after, 1),
            )

        valid_timestamps.append(now)
        self._requests[key] = valid_timestamps


rate_limiter = InMemoryRateLimiter()
