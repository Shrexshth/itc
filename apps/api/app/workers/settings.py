"""
ARQ Worker Settings & Job Functions per Section 4.1 & 14 (P0, P7).
"""

import uuid
from datetime import date
from typing import Any, Dict, Optional

from arq.connections import RedisSettings

from app.core.config import settings
from app.core.logging import logger
from app.db.session import async_session_maker
from app.services.recon.runner import execute_reconciliation_run


async def startup(ctx: Dict[str, Any]) -> None:
    logger.info("ARQ Worker starting up", redis_url=settings.REDIS_URL)


async def shutdown(ctx: Dict[str, Any]) -> None:
    logger.info("ARQ Worker shutting down")


async def sample_ping_task(ctx: Dict[str, Any], word: str) -> str:
    logger.info("Ping task executed", word=word)
    return f"pong: {word}"


async def run_reconciliation(
    ctx: Dict[str, Any],
    company_id: str,
    period_iso: str,
    books_upload_id: Optional[str] = None,
    gstr2b_upload_id: Optional[str] = None,
    triggered_by: Optional[str] = None,
    use_posting_date_fallback: bool = False,
) -> Dict[str, Any]:
    """ARQ background job for running reconciliation end-to-end."""
    logger.info(
        "Starting run_reconciliation job",
        company_id=company_id,
        period=period_iso,
    )
    async with async_session_maker() as db:
        run_obj, output, _, _ = await execute_reconciliation_run(
            db=db,
            company_id=uuid.UUID(company_id),
            period=date.fromisoformat(period_iso),
            books_upload_id=uuid.UUID(books_upload_id) if books_upload_id else None,
            gstr2b_upload_id=uuid.UUID(gstr2b_upload_id) if gstr2b_upload_id else None,
            triggered_by=uuid.UUID(triggered_by) if triggered_by else None,
            dry_run=False,
            use_posting_date_fallback=use_posting_date_fallback,
        )
        return {
            "run_id": str(run_obj.id) if run_obj else None,
            "summary": run_obj.summary if run_obj else {},
        }


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)
    on_startup = startup
    on_shutdown = shutdown
    functions = [sample_ping_task, run_reconciliation]
    max_jobs = settings.WORKER_CONCURRENCY
