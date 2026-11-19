"""
Tenant Isolation & Context.
Carries active tenant, authenticated actor context, impersonation metadata, and RBAC flags.
"""

import uuid
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class TenantContext:
    company_id: uuid.UUID
    user_id: Optional[uuid.UUID] = None
    role: str = "viewer"
    email: str = ""
    is_impersonating: bool = False
    impersonator_id: Optional[uuid.UUID] = None
    impersonation_reason: Optional[str] = None
    is_designated_approver: bool = False
    assigned_vendor_ids: List[uuid.UUID] = field(default_factory=list)
