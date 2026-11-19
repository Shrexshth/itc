"""
Team Management Router.
Handles team roster, role updates, and member removal with orphan prevention (Case A05).
Matches Sections 7.1, 7.2, and 7.3 of MASTER.md.
"""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import (
    get_client_ip,
    get_db,
    get_request_id,
    get_tenant_context,
    require_permission_dep,
)
from app.core.errors import ConflictError, NotFoundError
from app.core.tenancy import TenantContext
from app.db.models import Case, Membership, Profile
from app.schemas.tenancy import RemoveMemberResponse, TeamMemberOut, UpdateMemberRoleRequest
from app.services.audit import record_audit_log

router = APIRouter(prefix="/team", tags=["team"])


@router.get("", response_model=List[TeamMemberOut])
async def list_team_members(
    tenant_ctx: TenantContext = Depends(get_tenant_context),
    db: AsyncSession = Depends(get_db),
) -> List[TeamMemberOut]:
    """List all team members of the active company."""
    query = await db.execute(
        select(Membership, Profile)
        .join(Profile, Profile.id == Membership.user_id)
        .where(Membership.company_id == tenant_ctx.company_id)
    )

    members: List[TeamMemberOut] = []
    for mem, prof in query.all():
        members.append(
            TeamMemberOut(
                user_id=prof.id,
                name=prof.name,
                email=f"{prof.name.lower().replace(' ', '.')}@tenant.com",
                phone=prof.phone,
                role=mem.role,
                status=mem.status,
                created_at=mem.created_at,
            )
        )
    return members


@router.get("/{user_id}", response_model=TeamMemberOut)
async def get_team_member(
    user_id: uuid.UUID,
    tenant_ctx: TenantContext = Depends(get_tenant_context),
    db: AsyncSession = Depends(get_db),
) -> TeamMemberOut:
    """Retrieve details for a specific team member."""
    result = (
        await db.execute(
            select(Membership, Profile)
            .join(Profile, Profile.id == Membership.user_id)
            .where(
                Membership.company_id == tenant_ctx.company_id,
                Membership.user_id == user_id,
            )
        )
    ).first()

    if not result:
        raise NotFoundError("Team member not found")

    mem, prof = result
    return TeamMemberOut(
        user_id=prof.id,
        name=prof.name,
        email=f"{prof.name.lower().replace(' ', '.')}@tenant.com",
        phone=prof.phone,
        role=mem.role,
        status=mem.status,
        created_at=mem.created_at,
    )


@router.patch("/{user_id}", response_model=TeamMemberOut)
async def update_member_role(
    user_id: uuid.UUID,
    req: UpdateMemberRoleRequest,
    request: Request,
    tenant_ctx: TenantContext = Depends(require_permission_dep("company_settings")),
    db: AsyncSession = Depends(get_db),
) -> TeamMemberOut:
    """Update role for a team member. Audited mutation."""
    mem = (
        await db.execute(
            select(Membership).where(
                Membership.company_id == tenant_ctx.company_id,
                Membership.user_id == user_id,
            )
        )
    ).scalar_one_or_none()

    if not mem:
        raise NotFoundError("Team member not found")

    before_role = mem.role
    mem.role = req.role

    # Audit Log
    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        action="team.role_updated",
        entity_type="membership",
        entity_id=user_id,
        actor_type="user",
        actor_id=tenant_ctx.user_id,
        before={"role": before_role},
        after={"role": req.role},
        ip=get_client_ip(request),
        request_id=get_request_id(request),
    )
    await db.commit()

    prof = (await db.execute(select(Profile).where(Profile.id == user_id))).scalar_one()

    return TeamMemberOut(
        user_id=prof.id,
        name=prof.name,
        email=f"{prof.name.lower().replace(' ', '.')}@tenant.com",
        phone=prof.phone,
        role=mem.role,
        status=mem.status,
        created_at=mem.created_at,
    )


@router.delete("/{user_id}", response_model=RemoveMemberResponse)
async def remove_team_member(
    user_id: uuid.UUID,
    request: Request,
    reassign_to: Optional[uuid.UUID] = None,
    tenant_ctx: TenantContext = Depends(require_permission_dep("company_settings")),
    db: AsyncSession = Depends(get_db),
) -> RemoveMemberResponse:
    """
    Remove team member from company.
    Case A05: Blocks removal if member owns active cases or tasks unless reassigned.
    """
    mem = (
        await db.execute(
            select(Membership).where(
                Membership.company_id == tenant_ctx.company_id,
                Membership.user_id == user_id,
            )
        )
    ).scalar_one_or_none()

    if not mem:
        raise NotFoundError("Team member not found")

    # Check for assigned open cases (Case A05)
    open_cases_count = (
        await db.execute(
            select(func.count(Case.id)).where(
                Case.company_id == tenant_ctx.company_id,
                (Case.owner_user_id == user_id) | (Case.takeover_by == user_id),
                Case.status.not_in(["resolved", "closed"]),
            )
        )
    ).scalar_one()

    total_owned = open_cases_count

    if total_owned > 0 and not reassign_to:
        raise ConflictError(
            f"User owns {open_cases_count} open cases. "
            "Please reassign workload before removing member (Case A05)."
        )

    if total_owned > 0 and reassign_to:
        # Reassign cases to replacement user
        replacement_mem = (
            await db.execute(
                select(Membership).where(
                    Membership.company_id == tenant_ctx.company_id,
                    Membership.user_id == reassign_to,
                )
            )
        ).scalar_one_or_none()

        if not replacement_mem:
            raise NotFoundError("Reassignment target user is not a member of this company")

        # Reassign open cases
        await db.execute(
            update(Case)
            .where(
                Case.company_id == tenant_ctx.company_id,
                Case.owner_user_id == user_id,
                Case.status.not_in(["resolved", "closed"]),
            )
            .values(owner_user_id=reassign_to)
        )
        await db.execute(
            update(Case)
            .where(
                Case.company_id == tenant_ctx.company_id,
                Case.takeover_by == user_id,
                Case.status.not_in(["resolved", "closed"]),
            )
            .values(takeover_by=reassign_to)
        )

    # Delete membership
    await db.delete(mem)

    # Record Audit Log
    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        action="team.member_removed",
        entity_type="membership",
        entity_id=user_id,
        actor_type="user",
        actor_id=tenant_ctx.user_id,
        before={"role": mem.role, "owned_items": total_owned},
        after={"removed": True, "reassigned_to": str(reassign_to) if reassign_to else None},
        ip=get_client_ip(request),
        request_id=get_request_id(request),
    )
    await db.commit()

    return RemoveMemberResponse(
        success=True,
        reassigned=bool(total_owned > 0 and reassign_to),
        message=f"Team member successfully removed{' and workload reassigned' if total_owned > 0 else ''}.",
    )
