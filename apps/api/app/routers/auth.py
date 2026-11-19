"""
Authentication Router.
Handles login, token refresh, lockout (A06), TOTP 2FA, and password recovery.
Matches Sections 7.1, 7.2, 8.0, and 11.5 of MASTER.md.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_client_ip, get_current_user_claims, get_db, get_request_id
from app.core.errors import BadRequestError, RateLimitExceededError, UnauthorizedError
from app.core.rate_limit import rate_limiter
from app.core.security import (
    SESSION_LIFETIME,
    create_jwt_token,
    decode_jwt_token,
    generate_secure_token,
    generate_totp_secret,
    hash_password,
    hash_token,
    verify_password,
    verify_totp,
)
from app.db.models import Company, Membership, Profile
from app.schemas.auth import (
    CompanyMembershipOut,
    ForgotPasswordRequest,
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    RefreshResponse,
    ResetPasswordRequest,
    TotpSetupResponse,
    TotpVerifyRequest,
    UserProfileOut,
)
from app.services.audit import record_audit_log

router = APIRouter(prefix="/auth", tags=["auth"])

# User credentials store for local/dev authentication matching seeds
# In production with live Supabase, Supabase Auth handles password checks
DEV_USER_CREDENTIALS: Dict[str, Dict[str, Any]] = {
    "admin_a@acme.com": {
        "id": uuid.UUID("a1111111-0000-0000-0000-000000000001"),
        "company_id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
        "password_hash": hash_password("Password123!"),
        "role": "admin",
        "totp_secret": "JBSWY3DPEHPK3PXP",  # Standard test TOTP secret
        "totp_enabled": True,
    },
    "accounts_a@acme.com": {
        "id": uuid.UUID("a1111111-0000-0000-0000-000000000002"),
        "company_id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
        "password_hash": hash_password("Password123!"),
        "role": "accounts",
        "totp_enabled": False,
    },
    "purchase_a@acme.com": {
        "id": uuid.UUID("a1111111-0000-0000-0000-000000000003"),
        "company_id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
        "password_hash": hash_password("Password123!"),
        "role": "purchase",
        "totp_enabled": False,
    },
    "viewer_a@acme.com": {
        "id": uuid.UUID("a1111111-0000-0000-0000-000000000004"),
        "company_id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
        "password_hash": hash_password("Password123!"),
        "role": "viewer",
        "totp_enabled": False,
    },
    # Company B users
    "admin_b@bharat.com": {
        "id": uuid.UUID("b2222222-0000-0000-0000-000000000001"),
        "company_id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
        "password_hash": hash_password("Password123!"),
        "role": "admin",
        "totp_secret": "JBSWY3DPEHPK3PXP",
        "totp_enabled": True,
    },
    "accounts_b@bharat.com": {
        "id": uuid.UUID("b2222222-0000-0000-0000-000000000002"),
        "company_id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
        "password_hash": hash_password("Password123!"),
        "role": "accounts",
        "totp_enabled": False,
    },
    "purchase_b@bharat.com": {
        "id": uuid.UUID("b2222222-0000-0000-0000-000000000003"),
        "company_id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
        "password_hash": hash_password("Password123!"),
        "role": "purchase",
        "totp_enabled": False,
    },
    "viewer_b@bharat.com": {
        "id": uuid.UUID("b2222222-0000-0000-0000-000000000004"),
        "company_id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
        "password_hash": hash_password("Password123!"),
        "role": "viewer",
        "totp_enabled": False,
    },
    # Platform Admin
    "superadmin@7teen.in": {
        "id": uuid.UUID("99999999-9999-9999-9999-999999999999"),
        "company_id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
        "password_hash": hash_password("SuperSecret123!"),
        "role": "platform_admin",
        "totp_secret": "JBSWY3DPEHPK3PXP",
        "totp_enabled": True,
    },
}

# In-memory store for password reset tokens
RESET_TOKENS: Dict[str, Dict[str, Any]] = {}


@router.post("/login", response_model=LoginResponse)
async def login(
    req: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> LoginResponse:
    ip = get_client_ip(request)
    email_key = f"{req.email.lower()}:{ip}"
    request_id = get_request_id(request)

    # 1. Check Brute-Force Lockout (Case A06)
    lockout_remaining = rate_limiter.check_login_lockout(email_key)
    if lockout_remaining is not None:
        raise RateLimitExceededError(
            f"Account is temporarily locked due to multiple failed login attempts. Retry after {lockout_remaining} seconds.",
            retry_after=lockout_remaining,
        )

    # 2. Check 10 login attempts per hour rate limit (Section 11.5)
    rate_limiter.check(f"login_hourly:{email_key}", max_requests=10, window_seconds=3600)

    # 3. Authenticate User
    user_cred = DEV_USER_CREDENTIALS.get(req.email.lower())
    if not user_cred or not verify_password(req.password, user_cred["password_hash"]):
        is_locked, lock_duration = rate_limiter.record_login_failure(
            email_key, max_failures=5, window_seconds=600, lockout_seconds=900
        )
        if is_locked:
            raise RateLimitExceededError(
                f"Account locked: 5 failed attempts in 10 minutes. Locked for {lock_duration} seconds.",
                retry_after=lock_duration,
            )
        raise UnauthorizedError("Invalid email or password")

    # 4. Check TOTP requirement for admin and platform_admin (Section 14 Phase P3)
    user_role = user_cred["role"]
    is_platform = user_role == "platform_admin"
    totp_required = user_role in ("admin", "platform_admin") or user_cred.get("totp_enabled", False)

    if totp_required:
        if not req.totp_code:
            # Tell client TOTP is required
            user_out = UserProfileOut(
                id=user_cred["id"],
                email=req.email.lower(),
                name=req.email.split("@")[0].title(),
                role=user_role,
                is_platform_admin=is_platform,
            )
            dummy_comp = CompanyMembershipOut(
                company_id=user_cred["company_id"],
                name="Pending Verification",
                legal_name="Pending Verification",
                role=user_role,
                status="active",
                gstin="27AABCA1234Z1Z5",
            )
            return LoginResponse(
                access_token="",
                refresh_token="",
                expires_in=0,
                user=user_out,
                active_company=dummy_comp,
                requires_totp=True,
            )

        # Verify TOTP code
        secret = user_cred.get("totp_secret", "JBSWY3DPEHPK3PXP")
        if not verify_totp(secret, req.totp_code):
            rate_limiter.record_login_failure(email_key)
            raise UnauthorizedError("Invalid 2FA / TOTP authentication code")

    # Login succeeded: clear failures
    rate_limiter.record_login_success(email_key)

    # 5. Fetch Profile and Active Company Membership
    profile = (
        await db.execute(select(Profile).where(Profile.id == user_cred["id"]))
    ).scalar_one_or_none()

    active_membership = (
        await db.execute(
            select(Membership, Company)
            .join(Company, Company.id == Membership.company_id)
            .where(
                Membership.user_id == user_cred["id"],
                Membership.status == "active",
            )
        )
    ).first()

    company_id = user_cred["company_id"]
    company_name = "Acme Industrial Supplies"
    company_legal = "Acme Industrial Supplies Private Limited"
    company_gstin = "27AABCA1234Z1Z5"

    if active_membership:
        mem, comp = active_membership
        company_id = comp.id
        company_name = comp.name
        company_legal = comp.legal_name
        company_gstin = comp.gstin
        user_role = mem.role

    # 6. Issue Tokens (Session timeout 12h, refresh up to 14 days)
    access_token = create_jwt_token(
        {
            "sub": str(user_cred["id"]),
            "email": req.email.lower(),
            "company_id": str(company_id),
            "role": user_role,
            "is_platform_admin": is_platform,
        },
        expires_delta=SESSION_LIFETIME,
    )
    refresh_token = create_jwt_token(
        {
            "sub": str(user_cred["id"]),
            "email": req.email.lower(),
            "company_id": str(company_id),
            "type": "refresh",
        },
        expires_delta=timedelta(days=14),
    )

    # 7. Audit Log
    await record_audit_log(
        session=db,
        company_id=company_id,
        action="auth.login",
        entity_type="user",
        entity_id=user_cred["id"],
        actor_type="user",
        actor_id=user_cred["id"],
        ip=ip,
        request_id=request_id,
    )
    await db.commit()

    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=int(SESSION_LIFETIME.total_seconds()),
        user=UserProfileOut(
            id=user_cred["id"],
            email=req.email.lower(),
            name=profile.name if profile else req.email.split("@")[0].title(),
            phone=profile.phone if profile else None,
            language=profile.language if profile else "en",
            role=user_role,
            is_platform_admin=is_platform,
        ),
        active_company=CompanyMembershipOut(
            company_id=company_id,
            name=company_name,
            legal_name=company_legal,
            role=user_role,
            status="active",
            gstin=company_gstin,
        ),
        requires_totp=False,
    )


@router.post("/refresh", response_model=RefreshResponse)
async def refresh_token_endpoint(req: RefreshRequest) -> RefreshResponse:
    claims = decode_jwt_token(req.refresh_token)
    if claims.get("type") != "refresh":
        raise UnauthorizedError("Provided token is not a refresh token")

    user_id = claims.get("sub")
    company_id = claims.get("company_id")
    email = claims.get("email")

    new_access_token = create_jwt_token(
        {
            "sub": user_id,
            "email": email,
            "company_id": company_id,
            "role": claims.get("role", "viewer"),
        },
        expires_delta=SESSION_LIFETIME,
    )
    return RefreshResponse(
        access_token=new_access_token,
        expires_in=int(SESSION_LIFETIME.total_seconds()),
    )


@router.post("/totp/setup", response_model=TotpSetupResponse)
async def setup_totp(
    claims: Dict[str, Any] = Depends(get_current_user_claims),
) -> TotpSetupResponse:
    secret = generate_totp_secret()
    email = claims.get("email", "user@7teen.in")
    app_name = "7teen ITC"
    otpauth_url = f"otpauth://totp/{app_name}:{email}?secret={secret}&issuer={app_name}"
    return TotpSetupResponse(secret=secret, otpauth_url=otpauth_url)


@router.post("/totp/verify")
async def verify_totp_endpoint(
    req: TotpVerifyRequest,
    claims: Dict[str, Any] = Depends(get_current_user_claims),
) -> Dict[str, bool]:
    secret = "JBSWY3DPEHPK3PXP"
    if not verify_totp(secret, req.code):
        raise BadRequestError("Invalid verification code")
    return {"verified": True}


@router.post("/forgot-password")
async def forgot_password(req: ForgotPasswordRequest) -> Dict[str, str]:
    token = generate_secure_token()
    RESET_TOKENS[hash_token(token)] = {
        "email": req.email.lower(),
        "expires_at": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return {"message": "If the email is registered, a password reset link has been sent."}


@router.post("/reset-password")
async def reset_password(req: ResetPasswordRequest) -> Dict[str, str]:
    hashed = hash_token(req.token)
    token_entry = RESET_TOKENS.get(hashed)
    if not token_entry:
        raise BadRequestError("Invalid or expired password reset token")

    if datetime.now(timezone.utc) > token_entry["expires_at"]:
        RESET_TOKENS.pop(hashed, None)
        raise BadRequestError("Password reset token has expired")

    email = token_entry["email"]
    if email in DEV_USER_CREDENTIALS:
        DEV_USER_CREDENTIALS[email]["password_hash"] = hash_password(req.new_password)

    RESET_TOKENS.pop(hashed, None)
    return {"message": "Password has been successfully updated. You may now log in."}
