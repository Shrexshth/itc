"""
Company & Tenancy Switching Router.
Handles company listing, active company switching (A04), and company updates with optimistic locking (A16).
Matches Sections 7.1, 7.2, and 7.3 of MASTER.md.
"""

import uuid
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import (
    get_client_ip,
    get_current_user_claims,
    get_db,
    get_request_id,
    get_tenant_context,
    parse_if_match_header,
    require_permission_dep,
)
from app.core.errors import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)
from app.core.security import SESSION_LIFETIME, create_jwt_token
from app.core.tenancy import TenantContext
from app.db.models import Company, Membership
from app.schemas.auth import CompanyMembershipOut, SwitchCompanyResponse
from app.schemas.tenancy import CompanyDetailsOut, UpdateCompanyRequest
from app.services.audit import record_audit_log

router = APIRouter(tags=["companies"])


@router.get("/companies", response_model=List[CompanyMembershipOut])
async def list_user_companies(
    claims: Dict[str, Any] = Depends(get_current_user_claims),
    db: AsyncSession = Depends(get_db),
) -> List[CompanyMembershipOut]:
    """List all companies the authenticated user belongs to (Case A04)."""
    user_id_str = claims.get("sub")
    if not user_id_str:
        raise UnauthorizedError("Missing user identity")

    user_id = uuid.UUID(user_id_str)
    memberships_query = await db.execute(
        select(Membership, Company)
        .join(Company, Company.id == Membership.company_id)
        .where(
            Membership.user_id == user_id,
            Membership.status == "active",
        )
    )

    results: List[CompanyMembershipOut] = []
    for mem, comp in memberships_query.all():
        results.append(
            CompanyMembershipOut(
                company_id=comp.id,
                name=comp.name,
                legal_name=comp.legal_name,
                role=mem.role,
                status=mem.status,
                gstin=comp.gstin,
            )
        )
    return results


@router.post("/companies/{company_id}/switch", response_model=SwitchCompanyResponse)
async def switch_active_company(
    company_id: uuid.UUID,
    claims: Dict[str, Any] = Depends(get_current_user_claims),
    db: AsyncSession = Depends(get_db),
) -> SwitchCompanyResponse:
    """Switch the user's active company and receive an updated JWT token (Case A04)."""
    user_id_str = claims.get("sub")
    if not user_id_str:
        raise UnauthorizedError("Missing user identity")

    user_id = uuid.UUID(user_id_str)

    membership = (
        await db.execute(
            select(Membership, Company)
            .join(Company, Company.id == Membership.company_id)
            .where(
                Membership.user_id == user_id,
                Membership.company_id == company_id,
                Membership.status == "active",
            )
        )
    ).first()

    if not membership:
        raise ForbiddenError("User is not an active member of the requested company")

    mem, comp = membership

    new_access_token = create_jwt_token(
        {
            "sub": str(user_id),
            "email": claims.get("email", ""),
            "company_id": str(comp.id),
            "role": mem.role,
            "is_platform_admin": claims.get("is_platform_admin", False),
        },
        expires_delta=SESSION_LIFETIME,
    )

    return SwitchCompanyResponse(
        access_token=new_access_token,
        active_company=CompanyMembershipOut(
            company_id=comp.id,
            name=comp.name,
            legal_name=comp.legal_name,
            role=mem.role,
            status=mem.status,
            gstin=comp.gstin,
        ),
    )


@router.get("/company", response_model=CompanyDetailsOut)
async def get_active_company(
    response: Response,
    tenant_ctx: TenantContext = Depends(get_tenant_context),
    db: AsyncSession = Depends(get_db),
) -> CompanyDetailsOut:
    """Retrieve details and configuration of the active tenant."""
    comp = (
        await db.execute(select(Company).where(Company.id == tenant_ctx.company_id))
    ).scalar_one_or_none()

    if not comp:
        raise NotFoundError("Company not found")

    if response:
        response.headers["ETag"] = f'"{comp.version}"'

    return CompanyDetailsOut(
        id=comp.id,
        name=comp.name,
        legal_name=comp.legal_name,
        gstin=comp.gstin,
        pan=comp.pan,
        fy_start_month=comp.fy_start_month,
        timezone=comp.timezone,
        status=comp.status,
        version=comp.version,
        settings=comp.settings,
        feature_flags=comp.feature_flags,
    )


@router.patch("/company", response_model=CompanyDetailsOut)
async def update_active_company(
    req: UpdateCompanyRequest,
    request: Request,
    response: Response,
    expected_version: int = Depends(parse_if_match_header),
    tenant_ctx: TenantContext = Depends(require_permission_dep("company_settings")),
    db: AsyncSession = Depends(get_db),
) -> CompanyDetailsOut:
    """
    Update company settings with optimistic locking via If-Match header (Case A16).
    Emits an immutable audit log entry.
    """
    comp = (
        await db.execute(select(Company).where(Company.id == tenant_ctx.company_id))
    ).scalar_one_or_none()

    if not comp:
        raise NotFoundError("Company not found")

    # Optimistic locking concurrency check (Case A16)
    if comp.version != expected_version:
        raise ConflictError(
            f"Optimistic lock conflict: current version is {comp.version}, provided {expected_version}"
        )

    before_state = {
        "name": comp.name,
        "legal_name": comp.legal_name,
        "settings": comp.settings,
        "version": comp.version,
    }

    if req.name is not None:
        comp.name = req.name
    if req.legal_name is not None:
        comp.legal_name = req.legal_name
    if req.settings is not None:
        # Merge settings
        updated_settings = dict(comp.settings)
        updated_settings.update(req.settings)
        comp.settings = updated_settings
    if req.feature_flags is not None:
        updated_flags = dict(comp.feature_flags)
        updated_flags.update(req.feature_flags)
        comp.feature_flags = updated_flags

    # Increment version
    comp.version += 1

    after_state = {
        "name": comp.name,
        "legal_name": comp.legal_name,
        "settings": comp.settings,
        "version": comp.version,
    }

    # Record Audit Log
    await record_audit_log(
        session=db,
        company_id=comp.id,
        action="company.update",
        entity_type="company",
        entity_id=comp.id,
        actor_type="user",
        actor_id=tenant_ctx.user_id,
        before=before_state,
        after=after_state,
        ip=get_client_ip(request),
        request_id=get_request_id(request),
    )
    await db.commit()

    response.headers["ETag"] = f'"{comp.version}"'

    return CompanyDetailsOut(
        id=comp.id,
        name=comp.name,
        legal_name=comp.legal_name,
        gstin=comp.gstin,
        pan=comp.pan,
        fy_start_month=comp.fy_start_month,
        timezone=comp.timezone,
        status=comp.status,
        version=comp.version,
        settings=comp.settings,
        feature_flags=comp.feature_flags,
    )
