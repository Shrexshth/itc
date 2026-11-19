"""
Platform Admin Router.
Provides tenant creation, tenant inventory, and impersonation with auditing (Case A08).
Matches Sections 7.1, 7.2, and 7.3 of MASTER.md.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import (
    get_client_ip,
    get_current_user_claims,
    get_db,
    get_request_id,
)
from app.core.errors import ForbiddenError, NotFoundError, UnauthorizedError
from app.core.security import create_jwt_token
from app.core.settings_schema import CompanySettings
from app.db.models import Company, ImpersonationSession, Membership, Plan, PlatformAdmin, Profile
from app.schemas.tenancy import (
    CreateTenantRequest,
    ImpersonateTenantRequest,
    ImpersonateTenantResponse,
    TenantOut,
)
from app.services.audit import record_audit_log

router = APIRouter(prefix="/platform", tags=["platform"])


async def require_platform_admin(
    claims: Dict[str, Any] = Depends(get_current_user_claims),
    db: AsyncSession = Depends(get_db),
) -> uuid.UUID:
    """Ensure authenticated actor is a registered platform admin."""
    user_id_str = claims.get("sub")
    if not user_id_str:
        raise UnauthorizedError("Missing user identity")

    user_id = uuid.UUID(user_id_str)
    admin = (
        await db.execute(select(PlatformAdmin).where(PlatformAdmin.user_id == user_id))
    ).scalar_one_or_none()

    if not admin and not claims.get("is_platform_admin", False):
        raise ForbiddenError("Only platform administrators may access this console")

    return user_id


@router.get("/tenants", response_model=List[TenantOut])
async def list_tenants(
    admin_id: uuid.UUID = Depends(require_platform_admin),
    db: AsyncSession = Depends(get_db),
) -> List[TenantOut]:
    """List all tenant companies across the system."""
    query = await db.execute(select(Company).order_by(Company.created_at.desc()))
    companies = query.scalars().all()
    return [
        TenantOut(
            id=c.id,
            name=c.name,
            legal_name=c.legal_name,
            gstin=c.gstin,
            pan=c.pan,
            status=c.status,
            version=c.version,
            created_at=c.created_at,
        )
        for c in companies
    ]


@router.post("/tenants", response_model=TenantOut)
async def create_tenant(
    req: CreateTenantRequest,
    request: Request,
    admin_id: uuid.UUID = Depends(require_platform_admin),
    db: AsyncSession = Depends(get_db),
) -> TenantOut:
    """Create a new tenant company with default settings and admin membership."""
    plan = (await db.execute(select(Plan).where(Plan.code == req.plan_code))).scalar_one_or_none()
    plan_id = plan.id if plan else None

    company_id = uuid.uuid4()
    default_settings = CompanySettings().model_dump(mode="json")

    company = Company(
        id=company_id,
        name=req.name,
        legal_name=req.legal_name,
        gstin=req.gstin,
        pan=req.pan,
        plan_id=plan_id,
        status="active",
        settings=default_settings,
        feature_flags={"enable_whatsapp": True, "enable_voice": False},
    )
    db.add(company)

    # Create initial admin profile & membership
    admin_user_id = uuid.uuid4()
    profile = Profile(
        id=admin_user_id,
        name=req.admin_name,
        phone=None,
        language="en",
    )
    db.add(profile)

    membership = Membership(
        company_id=company_id,
        user_id=admin_user_id,
        role="admin",
        status="active",
    )
    db.add(membership)

    # Record Audit Log
    await record_audit_log(
        session=db,
        company_id=company_id,
        action="platform.tenant_created",
        entity_type="company",
        entity_id=company_id,
        actor_type="platform_admin",
        actor_id=admin_id,
        after={"name": req.name, "gstin": req.gstin, "admin_email": req.admin_email},
        ip=get_client_ip(request),
        request_id=get_request_id(request),
    )
    await db.commit()

    return TenantOut(
        id=company.id,
        name=company.name,
        legal_name=company.legal_name,
        gstin=company.gstin,
        pan=company.pan,
        status=company.status,
        version=company.version,
        created_at=company.created_at,
    )


@router.get("/tenants/{company_id}", response_model=TenantOut)
async def get_tenant(
    company_id: uuid.UUID,
    admin_id: uuid.UUID = Depends(require_platform_admin),
    db: AsyncSession = Depends(get_db),
) -> TenantOut:
    """Retrieve details for a specific tenant."""
    company = (
        await db.execute(select(Company).where(Company.id == company_id))
    ).scalar_one_or_none()

    if not company:
        raise NotFoundError("Tenant company not found")

    return TenantOut(
        id=company.id,
        name=company.name,
        legal_name=company.legal_name,
        gstin=company.gstin,
        pan=company.pan,
        status=company.status,
        version=company.version,
        created_at=company.created_at,
    )


@router.post("/tenants/{company_id}/impersonate", response_model=ImpersonateTenantResponse)
async def impersonate_tenant(
    company_id: uuid.UUID,
    req: ImpersonateTenantRequest,
    request: Request,
    admin_id: uuid.UUID = Depends(require_platform_admin),
    claims: Dict[str, Any] = Depends(get_current_user_claims),
    db: AsyncSession = Depends(get_db),
) -> ImpersonateTenantResponse:
    """
    Start time-boxed, audited impersonation of a tenant (Case A08).
    Returns an impersonation JWT with read-only viewer role by default and banner metadata.
    """
    company = (
        await db.execute(select(Company).where(Company.id == company_id))
    ).scalar_one_or_none()

    if not company:
        raise NotFoundError("Tenant company not found")

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=req.duration_minutes)
    session_id = uuid.uuid4()

    imp_session = ImpersonationSession(
        id=session_id,
        admin_user_id=admin_id,
        company_id=company_id,
        reason=req.reason,
        started_at=now,
        expires_at=expires_at,
    )
    db.add(imp_session)

    # Issue time-boxed impersonation token with read-only viewer role
    token = create_jwt_token(
        {
            "sub": str(admin_id),
            "email": claims.get("email", "platform_admin@7teen.in"),
            "company_id": str(company_id),
            "role": "viewer",  # read-only by default per MASTER.md A08
            "is_impersonating": True,
            "impersonation_session_id": str(session_id),
            "impersonation_reason": req.reason,
            "is_platform_admin": True,
        },
        expires_delta=timedelta(minutes=req.duration_minutes),
    )

    banner_msg = f"Impersonating {company.name}: '{req.reason}' (Read-Only session expires at {expires_at.strftime('%H:%M UTC')})"

    # Record Audit Log
    await record_audit_log(
        session=db,
        company_id=company_id,
        action="platform.impersonation_started",
        entity_type="impersonation_session",
        entity_id=session_id,
        actor_type="platform_admin",
        actor_id=admin_id,
        after={
            "reason": req.reason,
            "duration_minutes": req.duration_minutes,
            "expires_at": expires_at.isoformat(),
        },
        ip=get_client_ip(request),
        request_id=get_request_id(request),
    )
    await db.commit()

    return ImpersonateTenantResponse(
        impersonation_token=token,
        expires_at=expires_at,
        company_id=company_id,
        reason=req.reason,
        banner_message=banner_msg,
    )
