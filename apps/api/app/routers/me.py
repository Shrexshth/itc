"""
User Profile and Active Context Router.
Matches Section 7.2 of MASTER.md.
"""

import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user_claims, get_db
from app.core.errors import UnauthorizedError
from app.db.models import Company, Membership, PlatformAdmin, Profile

router = APIRouter(tags=["me"])


@router.get("/me", response_model=Dict[str, Any])
async def get_current_user_profile(
    claims: Dict[str, Any] = Depends(get_current_user_claims),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    user_id_str = claims.get("sub")
    if not user_id_str:
        raise UnauthorizedError("Missing user identity in token")

    user_id = uuid.UUID(user_id_str)
    profile = (await db.execute(select(Profile).where(Profile.id == user_id))).scalar_one_or_none()

    # Query all active memberships for this user
    memberships_query = await db.execute(
        select(Membership, Company)
        .join(Company, Company.id == Membership.company_id)
        .where(
            Membership.user_id == user_id,
            Membership.status == "active",
        )
    )
    memberships_rows = memberships_query.all()

    companies_out: List[Dict[str, Any]] = []
    active_company: Optional[Dict[str, Any]] = None
    target_company_id = claims.get("company_id")

    for mem, comp in memberships_rows:
        comp_dict = {
            "company_id": str(comp.id),
            "name": comp.name,
            "legal_name": comp.legal_name,
            "role": mem.role,
            "status": mem.status,
            "gstin": comp.gstin,
        }
        companies_out.append(comp_dict)
        if target_company_id and str(comp.id) == str(target_company_id):
            active_company = comp_dict

    if not active_company and companies_out:
        active_company = companies_out[0]

    is_platform_admin = (
        await db.execute(select(PlatformAdmin).where(PlatformAdmin.user_id == user_id))
    ).scalar_one_or_none() is not None

    return {
        "user": {
            "id": str(user_id),
            "email": claims.get("email", ""),
            "name": profile.name if profile else "User",
            "phone": profile.phone if profile else None,
            "language": profile.language if profile else "en",
            "role": active_company["role"] if active_company else "viewer",
            "is_platform_admin": is_platform_admin,
            "is_impersonating": claims.get("is_impersonating", False),
            "impersonation_reason": claims.get("impersonation_reason"),
        },
        "companies": companies_out,
        "active_company": active_company,
    }
