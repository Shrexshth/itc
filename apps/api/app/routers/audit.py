"""
Audit Log Router.
Allows viewing of append-only audit trail per Section 7.3 of MASTER.md.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, require_permission_dep
from app.core.tenancy import TenantContext
from app.db.models import AuditLog
from app.schemas.tenancy import AuditLogOut

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("", response_model=List[AuditLogOut])
async def list_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    entity_type: Optional[str] = Query(None),
    tenant_ctx: TenantContext = Depends(require_permission_dep("audit_view")),
    db: AsyncSession = Depends(get_db),
) -> List[AuditLogOut]:
    """Retrieve immutable audit logs scoped to active tenant (accessible by admin and viewer)."""
    stmt = (
        select(AuditLog)
        .where(AuditLog.company_id == tenant_ctx.company_id)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
    )

    if entity_type:
        stmt = stmt.where(AuditLog.entity_type == entity_type)

    result = await db.execute(stmt)
    entries = result.scalars().all()

    return [
        AuditLogOut(
            id=e.id,
            company_id=e.company_id,
            actor_type=e.actor_type,
            actor_id=e.actor_id,
            action=e.action,
            entity_type=e.entity_type,
            entity_id=e.entity_id,
            before=e.before,
            after=e.after,
            ip=e.ip,
            user_agent=e.user_agent,
            request_id=e.request_id,
            created_at=e.created_at,
        )
        for e in entries
    ]
