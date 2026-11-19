"""
Rate Limiting & Brute-force Lockout per Section 8.0 and 11.5 of MASTER.md.
"""

import time
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from app.core.errors import RateLimitExceededError


class RateLimiter:
    """Sliding-window rate limiter with in-memory state."""

    def __init__(self) -> None:
        self._requests: Dict[str, List[float]] = defaultdict(list)
        # Login failures: key -> list of failure timestamps
        self._login_failures: Dict[str, List[float]] = defaultdict(list)
        # Locked accounts/IPs: key -> locked_until timestamp
        self._locked_until: Dict[str, float] = {}

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        """Standard sliding-window rate limit check. Raises RateLimitExceededError (429)."""
        now = time.time()
        window_start = now - window_seconds
        timestamps = [ts for ts in self._requests[key] if ts > window_start]

        if len(timestamps) >= max_requests:
            retry_after = int(window_seconds - (now - timestamps[0]))
            raise RateLimitExceededError(
                f"Rate limit exceeded: max {max_requests} requests per {window_seconds}s.",
                retry_after=max(retry_after, 1),
            )

        timestamps.append(now)
        self._requests[key] = timestamps

    # --- Login Lockout per Section 8.0 (5 failures in 10 min -> 15 min lock) ---

    def record_login_failure(
        self,
        key: str,
        max_failures: int = 5,
        window_seconds: int = 600,
        lockout_seconds: int = 900,
    ) -> Tuple[bool, int]:
        """
        Record a failed login attempt.
        Returns (is_locked, remaining_seconds).
        """
        now = time.time()
        # Clean older failures
        window_start = now - window_seconds
        failures = [ts for ts in self._login_failures[key] if ts > window_start]
        failures.append(now)
        self._login_failures[key] = failures

        if len(failures) >= max_failures:
            locked_until = now + lockout_seconds
            self._locked_until[key] = locked_until
            return True, lockout_seconds

        return False, 0

    def check_login_lockout(self, key: str) -> Optional[int]:
        """
        Check if account/IP is currently locked out.
        Returns remaining lockout seconds if locked, or None if unlocked.
        """
        now = time.time()
        locked_until = self._locked_until.get(key)
        if locked_until is not None:
            if now < locked_until:
                return int(locked_until - now)
            # Lockout expired
            del self._locked_until[key]
            self._login_failures[key] = []
        return None

    def record_login_success(self, key: str) -> None:
        """Reset login failures on successful authentication."""
        self._login_failures.pop(key, None)
        self._locked_until.pop(key, None)

    def reset_all(self) -> None:
        """Reset all rate limiter states (useful for tests)."""
        self._requests.clear()
        self._login_failures.clear()
        self._locked_until.clear()


rate_limiter = RateLimiter()
