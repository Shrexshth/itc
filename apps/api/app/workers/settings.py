"""
ARQ Worker Settings & Skeleton per Section 4.1 & 14 (P0).
"""

from typing import Any, Dict

from arq.connections import RedisSettings

from app.core.config import settings
from app.core.logging import logger


async def startup(ctx: Dict[str, Any]) -> None:
    logger.info("ARQ Worker starting up", redis_url=settings.REDIS_URL)


async def shutdown(ctx: Dict[str, Any]) -> None:
    logger.info("ARQ Worker shutting down")


async def sample_ping_task(ctx: Dict[str, Any], word: str) -> str:
    logger.info("Ping task executed", word=word)
    return f"pong: {word}"


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)
    on_startup = startup
    on_shutdown = shutdown
    functions = [sample_ping_task]
    max_jobs = settings.WORKER_CONCURRENCY
