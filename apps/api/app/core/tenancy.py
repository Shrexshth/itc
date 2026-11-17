"""
Tenant Isolation and Context.
Enforces company_id scoping across repository calls and request lifecycle.
"""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class TenantContext:
    company_id: UUID
    user_id: UUID
    role: str
