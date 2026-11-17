"""
Common FastAPI Dependencies.
Provides Clock, Request IDs, and Auth Context.
"""

from fastapi import Request

from app.core.clock import Clock, get_clock


def get_current_clock() -> Clock:
    return get_clock()


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")
