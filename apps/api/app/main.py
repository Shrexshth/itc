"""
7teen ITC Follow-up Portal - FastAPI Main Application.
"""

import uuid
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, Callable

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from app.core.config import settings
from app.core.errors import APIError, api_error_handler, generic_exception_handler
from app.core.logging import logger, setup_logging
from app.routers import (
    audit,
    auth,
    companies,
    health,
    invites,
    me,
    platform,
    recon,
    team,
    uploads,
    vendors,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    setup_logging()
    logger.info("Application starting up", env=settings.APP_ENV)
    yield
    logger.info("Application shutting down")


app = FastAPI(
    title="7teen ITC Follow-up Portal API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_id_and_logging_middleware(
    request: Request, call_next: Callable[[Request], Any]
) -> Response:
    request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())
    request.state.request_id = request_id

    # Bind request_id to structlog context
    import structlog

    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(request_id=request_id)

    response: Response = await call_next(request)
    response.headers["X-Request-Id"] = request_id
    return response


# Exception Handlers
app.add_exception_handler(APIError, api_error_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Routers
app.include_router(health.router)
app.include_router(auth.router, prefix="/api/v1")
app.include_router(me.router, prefix="/api/v1")
app.include_router(companies.router, prefix="/api/v1")
app.include_router(invites.router, prefix="/api/v1")
app.include_router(team.router, prefix="/api/v1")
app.include_router(platform.router, prefix="/api/v1")
app.include_router(audit.router, prefix="/api/v1")
app.include_router(vendors.router, prefix="/api/v1")
app.include_router(uploads.router, prefix="/api/v1")
app.include_router(recon.router, prefix="/api/v1")
