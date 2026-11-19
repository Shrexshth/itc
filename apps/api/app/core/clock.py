"""
Clock Service & Interface.
Provides consistent UTC time and supports time-traveling / freezing in tests.
"""

from datetime import datetime, timezone
from typing import Protocol


class Clock(Protocol):
    def now_utc(self) -> datetime: ...


class SystemClock:
    def now_utc(self) -> datetime:
        return datetime.now(timezone.utc)


system_clock = SystemClock()


def get_clock() -> Clock:
    return system_clock


def utc_now() -> datetime:
    return system_clock.now_utc()
