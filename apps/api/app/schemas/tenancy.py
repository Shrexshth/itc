"""
Pydantic schemas for Company, Team, Invites, and Platform Admin.
Matches Sections 7.1, 7.2, and 7.3 of MASTER.md.
"""

import uuid
from datetime import datetime
from typing import Annotated, Any, Dict, Optional

from pydantic import BaseModel, Field

EmailStr = Annotated[str, Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]

# --- Company Schemas ---


class CompanyDetailsOut(BaseModel):
    id: uuid.UUID
    name: str
    legal_name: str
    gstin: str
    pan: str
    fy_start_month: int
    timezone: str
    status: str
    version: int
    settings: Dict[str, Any]
    feature_flags: Dict[str, Any]


class UpdateCompanyRequest(BaseModel):
    name: Optional[str] = None
    legal_name: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    feature_flags: Optional[Dict[str, Any]] = None


# --- Invite Schemas ---


class CreateInviteRequest(BaseModel):
    email: EmailStr
    role: str = Field(..., pattern="^(admin|accounts|purchase|viewer)$")


class InviteOut(BaseModel):
    id: uuid.UUID
    email: str
    role: str
    expires_at: datetime
    accepted_at: Optional[datetime] = None
    invited_by: Optional[uuid.UUID] = None


class AcceptInviteRequest(BaseModel):
    name: str
    password: str = Field(..., min_length=8)


# --- Team Schemas ---


class TeamMemberOut(BaseModel):
    user_id: uuid.UUID
    name: str
    email: str
    phone: Optional[str] = None
    role: str
    status: str
    created_at: datetime


class UpdateMemberRoleRequest(BaseModel):
    role: str = Field(..., pattern="^(admin|accounts|purchase|viewer)$")


class RemoveMemberResponse(BaseModel):
    success: bool
    reassigned: bool = False
    message: str


# --- Platform Admin Schemas ---


class CreateTenantRequest(BaseModel):
    name: str
    legal_name: str
    gstin: str
    pan: str
    plan_code: str = "growth"
    admin_email: EmailStr
    admin_name: str


class TenantOut(BaseModel):
    id: uuid.UUID
    name: str
    legal_name: str
    gstin: str
    pan: str
    status: str
    version: int
    created_at: datetime


class ImpersonateTenantRequest(BaseModel):
    reason: str = Field(..., min_length=10, description="Audit reason for impersonation")
    duration_minutes: int = Field(default=60, ge=5, le=240)


class ImpersonateTenantResponse(BaseModel):
    impersonation_token: str
    expires_at: datetime
    company_id: uuid.UUID
    reason: str
    banner_message: str


# --- Audit Schemas ---


class AuditLogOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    actor_type: str
    actor_id: Optional[str] = None
    action: str
    entity_type: str
    entity_id: Optional[str] = None
    before: Optional[Dict[str, Any]] = None
    after: Optional[Dict[str, Any]] = None
    ip: Optional[str] = None
    user_agent: Optional[str] = None
    request_id: Optional[str] = None
    created_at: datetime
