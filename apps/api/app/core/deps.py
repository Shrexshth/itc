"""
FastAPI Dependencies for Authentication, Tenancy Context, RBAC, and Concurrency.
Matches Sections 7.1, 7.3, 11, and Phase P3 of MASTER.md.
"""

import uuid
from typing import Any, AsyncGenerator, Callable, Dict, Optional

from fastapi import Depends, Header, Request
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock, get_clock
from app.core.errors import (
    BadRequestError,
    ForbiddenError,
    PreconditionFailedError,
    UnauthorizedError,
)
from app.core.permissions import PermissionAction, check_permission
from app.core.security import decode_jwt_token
from app.core.tenancy import TenantContext
from app.db.models import ImpersonationSession, Membership, PlatformAdmin
from app.db.session import async_session_maker


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Provide transactional async session for requests."""
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


def get_current_clock() -> Clock:
    return get_clock()


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"


def get_current_user_claims(request: Request) -> Dict[str, Any]:
    """Extract and decode Bearer JWT from Authorization header."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise UnauthorizedError("Missing or invalid Authorization header")

    token = auth_header[7:].strip()
    return decode_jwt_token(token)


async def get_tenant_context(
    request: Request,
    claims: Dict[str, Any] = Depends(get_current_user_claims),
    db: AsyncSession = Depends(get_db),
    x_company_id: Optional[str] = Header(None, alias="X-Company-Id"),
) -> TenantContext:
    """
    Validate active company header, verify user membership or platform impersonation,
    and configure PostgreSQL session variables for RLS.
    """
    if not x_company_id:
        # Fall back to claim company_id if present
        x_company_id = claims.get("company_id")

    if not x_company_id:
        raise BadRequestError("X-Company-Id header is required")

    try:
        company_id = uuid.UUID(x_company_id)
    except ValueError as e:
        raise BadRequestError(f"Invalid company UUID: {x_company_id}") from e

    user_id_str = claims.get("sub")
    if not user_id_str:
        raise UnauthorizedError("Token does not contain a valid user identity (sub)")

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError as e:
        raise UnauthorizedError("Invalid user ID in token") from e

    email = claims.get("email", "")

    # Check for platform admin impersonation (Case A08)
    is_platform_admin = (
        await db.execute(select(PlatformAdmin).where(PlatformAdmin.user_id == user_id))
    ).scalar_one_or_none() is not None

    impersonation_session_id = claims.get("impersonation_session_id")
    if is_platform_admin and impersonation_session_id:
        imp_session = (
            await db.execute(
                select(ImpersonationSession).where(
                    ImpersonationSession.id == uuid.UUID(impersonation_session_id),
                    ImpersonationSession.company_id == company_id,
                    ImpersonationSession.ended_at.is_(None),
                )
            )
        ).scalar_one_or_none()

        if imp_session:
            # Platform admin impersonating company in read-only mode by default
            tenant_ctx = TenantContext(
                company_id=company_id,
                user_id=user_id,
                role="viewer",  # read-only by default per MASTER.md
                email=email,
                is_impersonating=True,
                impersonator_id=user_id,
                impersonation_reason=imp_session.reason,
            )
            # Set RLS session variables
            await db.execute(
                text("SELECT set_config('app.current_company_id', :cid, true)"),
                {"cid": str(company_id)},
            )
            await db.execute(
                text("SELECT set_config('app.current_user_id', :uid, true)"),
                {"uid": str(user_id)},
            )
            return tenant_ctx

    # Regular Tenant Membership validation (Case A01, A04)
    membership = (
        await db.execute(
            select(Membership).where(
                Membership.company_id == company_id,
                Membership.user_id == user_id,
                Membership.status == "active",
            )
        )
    ).scalar_one_or_none()

    if not membership:
        raise ForbiddenError("User is not an active member of this company")

    tenant_ctx = TenantContext(
        company_id=company_id,
        user_id=user_id,
        role=membership.role,
        email=email,
        is_designated_approver=claims.get("is_designated_approver", False),
    )

    # Set PostgreSQL session variables for RLS
    await db.execute(
        text("SELECT set_config('app.current_company_id', :cid, true)"),
        {"cid": str(company_id)},
    )
    await db.execute(
        text("SELECT set_config('app.current_user_id', :uid, true)"),
        {"uid": str(user_id)},
    )

    return tenant_ctx


def require_permission_dep(
    action: PermissionAction,
) -> Callable[[TenantContext], TenantContext]:
    """Factory creating a FastAPI dependency enforcing RBAC action permission."""

    def dependency(tenant_ctx: TenantContext = Depends(get_tenant_context)) -> TenantContext:
        if not check_permission(
            tenant_ctx.role,
            action,
            is_designated_approver=tenant_ctx.is_designated_approver,
        ):
            raise ForbiddenError(
                f"Role '{tenant_ctx.role}' does not have permission to execute '{action}'"
            )
        return tenant_ctx

    return dependency


def parse_if_match_header(if_match: Optional[str] = Header(None, alias="If-Match")) -> int:
    """Parse and validate If-Match version header for optimistic locking (Case A16)."""
    if not if_match:
        raise PreconditionFailedError(
            "If-Match header is required for updates (optimistic locking)"
        )

    clean = if_match.strip().strip('"').strip("'")
    try:
        return int(clean)
    except ValueError as e:
        raise BadRequestError(f"Invalid If-Match version: {if_match}") from e
