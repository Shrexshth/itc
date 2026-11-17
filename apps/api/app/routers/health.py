"""
Health and readiness endpoints per Section 7.2 of MASTER.md.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.clock import Clock
from app.core.deps import get_current_clock

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    env: str


@router.get("/healthz", response_model=HealthResponse)
async def healthz(clock: Clock = Depends(get_current_clock)) -> HealthResponse:
    from app.core.config import settings

    return HealthResponse(
        status="healthy",
        timestamp=clock.now_utc().isoformat(),
        env=settings.APP_ENV,
    )


@router.get("/readyz", response_model=HealthResponse)
async def readyz(clock: Clock = Depends(get_current_clock)) -> HealthResponse:
    from app.core.config import settings

    return HealthResponse(
        status="ready",
        timestamp=clock.now_utc().isoformat(),
        env=settings.APP_ENV,
    )
