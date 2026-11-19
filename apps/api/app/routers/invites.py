"""
Invites Router.
Handles team member invitations, single-use validation, 7-day expiration, and acceptance (Case A03).
Matches Sections 7.1, 7.2, and 7.3 of MASTER.md.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import (
    get_client_ip,
    get_db,
    get_request_id,
    require_permission_dep,
)
from app.core.errors import BadRequestError, ConflictError, NotFoundError
from app.core.security import generate_secure_token, hash_password, hash_token
from app.core.tenancy import TenantContext
from app.db.models import Invite, Membership, Profile
from app.routers.auth import DEV_USER_CREDENTIALS
from app.schemas.tenancy import AcceptInviteRequest, CreateInviteRequest, InviteOut
from app.services.audit import record_audit_log

router = APIRouter(prefix="/invites", tags=["invites"])


@router.post("", response_model=InviteOut)
async def create_invite(
    req: CreateInviteRequest,
    request: Request,
    tenant_ctx: TenantContext = Depends(require_permission_dep("company_settings")),
    db: AsyncSession = Depends(get_db),
) -> InviteOut:
    """
    Issue a new single-use 7-day invite to join the active tenant (Case A03).
    If the invited user already exists, they are directly added to the company.
    """
    clean_email = req.email.lower()

    # Check if user already exists
    existing_cred = DEV_USER_CREDENTIALS.get(clean_email)
    if existing_cred:
        existing_user_id = existing_cred["id"]
        # Add to company directly per Case A03: "existing users are added to the new company"
        existing_mem = (
            await db.execute(
                select(Membership).where(
                    Membership.company_id == tenant_ctx.company_id,
                    Membership.user_id == existing_user_id,
                )
            )
        ).scalar_one_or_none()

        if existing_mem:
            raise ConflictError("User is already a member of this company")

        new_mem = Membership(
            company_id=tenant_ctx.company_id,
            user_id=existing_user_id,
            role=req.role,
            status="active",
        )
        db.add(new_mem)

        # Audit
        await record_audit_log(
            session=db,
            company_id=tenant_ctx.company_id,
            action="team.invite_existing_user",
            entity_type="membership",
            entity_id=existing_user_id,
            actor_type="user",
            actor_id=tenant_ctx.user_id,
            after={"email": clean_email, "role": req.role},
            ip=get_client_ip(request),
            request_id=get_request_id(request),
        )
        await db.commit()

        now = datetime.now(timezone.utc)
        return InviteOut(
            id=uuid.uuid4(),
            email=clean_email,
            role=req.role,
            expires_at=now + timedelta(days=7),
            accepted_at=now,
            invited_by=tenant_ctx.user_id,
        )

    # User does not yet exist: create single-use 7-day invite token (Case A03)
    raw_token = generate_secure_token(32)
    token_hashed = hash_token(raw_token)
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    invite = Invite(
        company_id=tenant_ctx.company_id,
        email=clean_email,
        role=req.role,
        token_hash=token_hashed,
        expires_at=expires_at,
        invited_by=tenant_ctx.user_id,
    )
    db.add(invite)

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        action="team.invite_created",
        entity_type="invite",
        entity_id=invite.id,
        actor_type="user",
        actor_id=tenant_ctx.user_id,
        after={"email": clean_email, "role": req.role, "expires_at": expires_at.isoformat()},
        ip=get_client_ip(request),
        request_id=get_request_id(request),
    )
    await db.commit()

    return InviteOut(
        id=invite.id,
        email=invite.email,
        role=invite.role,
        expires_at=invite.expires_at,
        accepted_at=None,
        invited_by=invite.invited_by,
    )


@router.post("/{token}/accept", response_model=Dict[str, Any])
async def accept_invite(
    token: str,
    req: AcceptInviteRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """
    Accept an invite using the raw secret token (Case A03).
    Rejects expired or already accepted invites.
    """
    token_hashed = hash_token(token)
    invite = (
        await db.execute(select(Invite).where(Invite.token_hash == token_hashed))
    ).scalar_one_or_none()

    if not invite:
        raise NotFoundError("Invalid or unknown invite token")

    # Check already accepted (single-use A03)
    if invite.accepted_at is not None:
        raise ConflictError("This invite has already been accepted and cannot be reused")

    # Check expired (7-day expiry A03)
    if datetime.now(timezone.utc) > invite.expires_at:
        raise BadRequestError("This invite has expired")

    # Create new profile and membership
    new_user_id = uuid.uuid4()
    profile = Profile(
        id=new_user_id,
        name=req.name,
        phone=None,
        language="en",
    )
    db.add(profile)

    membership = Membership(
        company_id=invite.company_id,
        user_id=new_user_id,
        role=invite.role,
        status="active",
    )
    db.add(membership)

    # Mark invite as accepted
    invite.accepted_at = datetime.now(timezone.utc)

    # Save credentials for dev authentication
    DEV_USER_CREDENTIALS[invite.email.lower()] = {
        "id": new_user_id,
        "company_id": invite.company_id,
        "password_hash": hash_password(req.password),
        "role": invite.role,
        "totp_enabled": invite.role in ("admin", "platform_admin"),
    }

    # Record Audit Log
    await record_audit_log(
        session=db,
        company_id=invite.company_id,
        action="team.invite_accepted",
        entity_type="membership",
        entity_id=new_user_id,
        actor_type="user",
        actor_id=new_user_id,
        after={"email": invite.email, "role": invite.role},
        ip=get_client_ip(request),
        request_id=get_request_id(request),
    )
    await db.commit()

    return {
        "success": True,
        "message": "Invite successfully accepted. You may now log in.",
        "user_id": str(new_user_id),
        "company_id": str(invite.company_id),
    }
