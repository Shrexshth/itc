"""
Typed API Exceptions and Error Responses per Section 7.1 of MASTER.md.
"""

from typing import Any, Dict, Optional

from fastapi import Request, Response
from fastapi.responses import JSONResponse


class APIError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}


class NotFoundError(APIError):
    def __init__(
        self,
        message: str = "Resource not found",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(code="NOT_FOUND", message=message, status_code=404, details=details)


class UnauthorizedError(APIError):
    def __init__(
        self,
        message: str = "Authentication required",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(code="UNAUTHORIZED", message=message, status_code=401, details=details)


class ForbiddenError(APIError):
    def __init__(
        self,
        message: str = "Permission denied",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(code="FORBIDDEN", message=message, status_code=403, details=details)


class ConflictError(APIError):
    def __init__(
        self,
        message: str = "Conflict with current state",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(code="CONFLICT", message=message, status_code=409, details=details)


class ValidationError(APIError):
    def __init__(
        self,
        message: str = "Validation failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(code="VALIDATION_ERROR", message=message, status_code=422, details=details)


class BadRequestError(APIError):
    def __init__(
        self,
        message: str = "Bad request",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(code="BAD_REQUEST", message=message, status_code=400, details=details)


class PreconditionFailedError(APIError):
    def __init__(
        self,
        message: str = "Precondition failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            code="PRECONDITION_FAILED", message=message, status_code=412, details=details
        )


class RateLimitExceededError(APIError):
    def __init__(self, message: str = "Rate limit exceeded", retry_after: int = 60):
        super().__init__(
            code="RATE_LIMIT_EXCEEDED",
            message=message,
            status_code=429,
            details={"retry_after": retry_after},
        )
        self.retry_after = retry_after


async def api_error_handler(request: Request, exc: Exception) -> Response:
    request_id = getattr(request.state, "request_id", "unknown")
    if isinstance(exc, APIError):
        headers = {}
        if isinstance(exc, RateLimitExceededError):
            headers["Retry-After"] = str(exc.retry_after)
        return JSONResponse(
            status_code=exc.status_code,
            headers=headers,
            content={
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                    "request_id": request_id,
                }
            },
        )
    return await generic_exception_handler(request, exc)


async def generic_exception_handler(request: Request, exc: Exception) -> Response:
    request_id = getattr(request.state, "request_id", "unknown")
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please contact support with request ID.",
                "details": {},
                "request_id": request_id,
            }
        },
    )
