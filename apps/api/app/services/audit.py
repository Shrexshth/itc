"""
Audit Service for append-only audit trail logging.
Matches Sections 6.6, 6.7, and Phase P3 of MASTER.md.
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import AuditLog


async def record_audit_log(
    session: AsyncSession,
    company_id: uuid.UUID,
    action: str,
    entity_type: str,
    entity_id: Optional[Any] = None,
    actor_type: str = "user",
    actor_id: Optional[Any] = None,
    before: Optional[Dict[str, Any]] = None,
    after: Optional[Dict[str, Any]] = None,
    ip: Optional[str] = None,
    user_agent: Optional[str] = None,
    request_id: Optional[str] = None,
) -> AuditLog:
    """Record an immutable append-only audit log entry."""
    entry = AuditLog(
        company_id=company_id,
        actor_type=actor_type,
        actor_id=str(actor_id) if actor_id is not None else None,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        before=before or {},
        after=after or {},
        ip=ip,
        user_agent=user_agent,
        request_id=request_id,
        created_at=datetime.now(timezone.utc),
    )
    session.add(entry)
    await session.flush()
    return entry
