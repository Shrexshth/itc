"""
Pydantic schemas for Authentication and User/Tenancy Identity.
Matches Sections 7.1, 7.2, and 8.0 of MASTER.md.
"""

import uuid
from typing import Annotated, Optional

from pydantic import BaseModel, Field

EmailStr = Annotated[str, Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    totp_code: Optional[str] = None


class UserProfileOut(BaseModel):
    id: uuid.UUID
    email: str
    name: str
    phone: Optional[str] = None
    language: str = "en"
    avatar_url: Optional[str] = None
    role: str
    is_platform_admin: bool = False
    is_impersonating: bool = False
    impersonation_reason: Optional[str] = None


class CompanyMembershipOut(BaseModel):
    company_id: uuid.UUID
    name: str
    legal_name: str
    role: str
    status: str
    gstin: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 43200  # 12 hours
    user: UserProfileOut
    active_company: CompanyMembershipOut
    requires_totp: bool = False


class RefreshRequest(BaseModel):
    refresh_token: str


class RefreshResponse(BaseModel):
    access_token: str
    expires_in: int = 43200


class SwitchCompanyRequest(BaseModel):
    pass


class SwitchCompanyResponse(BaseModel):
    access_token: str
    active_company: CompanyMembershipOut


class TotpSetupResponse(BaseModel):
    secret: str
    otpauth_url: str


class TotpVerifyRequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=6)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8)
