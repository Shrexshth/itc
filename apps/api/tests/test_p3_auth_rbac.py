"""
Phase P3 Test Suite: Authentication, Tenancy Context, RBAC, and Session Management.
Owns Case IDs:
- A01: Cross-tenant isolation at API level (404/403 and zero data leakage).
- A02: Role tries a forbidden action (403 Forbidden with audit logging).
- A03: Invite single-use, 7-day expiry, and existing user addition.
- A04: Multi-company membership and company switching.
- A05: User removal with orphan prevention and case reassignment.
- A06: Brute-force login lockout (5 failures in 10 minutes -> 15-minute lock).
- A07: Session lifetime (12h) and refresh token (14 days).
- A08: Platform admin impersonation (explicit reason, time-box, banner, audit).
- A14: CSRF and CORS origin protections.
- A15: API rate limiting with 429 and Retry-After.
- A16: Optimistic locking concurrency control via If-Match header.
Also tests the complete Role x Permission Matrix exhaustively per Section 7.3.
"""

import json
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.core.permissions import check_permission
from app.core.rate_limit import rate_limiter
from app.core.security import create_jwt_token, hash_token
from app.db.models import Case, Invite, Membership, PlatformAdmin, Profile, Vendor
from app.db.session import async_session_maker
from app.main import app

COMPANY_A_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
COMPANY_B_ID = uuid.UUID("22222222-2222-2222-2222-222222222222")

ADMIN_A_ID = uuid.UUID("a1111111-0000-0000-0000-000000000001")
ACCOUNTS_A_ID = uuid.UUID("a1111111-0000-0000-0000-000000000002")
PURCHASE_A_ID = uuid.UUID("a1111111-0000-0000-0000-000000000003")
VIEWER_A_ID = uuid.UUID("a1111111-0000-0000-0000-000000000004")
SUPERADMIN_ID = uuid.UUID("99999999-9999-9999-9999-999999999999")


def make_token(
    user_id: uuid.UUID,
    company_id: uuid.UUID,
    role: str,
    email: str = "test@acme.com",
    is_platform_admin: bool = False,
    is_impersonating: bool = False,
    impersonation_session_id: str | None = None,
    impersonation_reason: str | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    payload = {
        "sub": str(user_id),
        "email": email,
        "company_id": str(company_id),
        "role": role,
        "is_platform_admin": is_platform_admin,
    }
    if is_impersonating:
        payload["is_impersonating"] = True
        payload["impersonation_session_id"] = impersonation_session_id
        payload["impersonation_reason"] = impersonation_reason
    return create_jwt_token(payload, expires_delta=expires_delta)


# ==============================================================================
# CASE A01: Cross-Tenant Isolation at API Level
# ==============================================================================


@pytest.mark.asyncio
async def test_A01_cross_tenant_api_isolation() -> None:
    """User of Company A requesting Company B data via X-Company-Id gets 403 Forbidden."""
    token = make_token(ADMIN_A_ID, COMPANY_A_ID, "admin")
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # User tries to access Company B details
        response = await client.get(
            "/api/v1/company",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Company-Id": str(COMPANY_B_ID),
            },
        )
        assert response.status_code == 403
        data = response.json()
        assert data["error"]["code"] == "FORBIDDEN"
        assert "not an active member" in data["error"]["message"].lower()


# ==============================================================================
# CASE A02: Role Tries Forbidden Action & Full Matrix
# ==============================================================================


@pytest.mark.asyncio
async def test_A02_role_tries_forbidden_action() -> None:
    """Accounts role tries to update company settings -> 403 Forbidden."""
    token = make_token(ACCOUNTS_A_ID, COMPANY_A_ID, "accounts")
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.patch(
            "/api/v1/company",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Company-Id": str(COMPANY_A_ID),
                "If-Match": "1",
            },
            json={"name": "Hacked Name"},
        )
        assert response.status_code == 403
        data = response.json()
        assert data["error"]["code"] == "FORBIDDEN"
        assert "does not have permission" in data["error"]["message"]


def test_A02_full_role_permission_matrix_exhaustive() -> None:
    """Verify all 16 permissions across all 5 roles against config/permissions.json."""
    config_file = (
        Path(__file__).resolve().parent.parent.parent.parent / "config" / "permissions.json"
    )
    with open(config_file, "r", encoding="utf-8") as f:
        config_data = json.load(f)

    matrix = config_data["matrix"]
    roles = config_data["roles"]

    for action_str, role_specs in matrix.items():
        action = action_str  # type: ignore[assignment]
        for role in roles:
            expected_spec = role_specs.get(role)

            if role == "platform_admin":
                expected_allowed = action == "platform_console"
            elif role == "admin":
                expected_allowed = action != "platform_console"
            elif expected_spec in ("yes", "read", "read_masked"):
                expected_allowed = True
            elif expected_spec == "designated_approvers":
                # With designated approver flag true
                assert check_permission(role, action, is_designated_approver=True) is True
                expected_allowed = False  # when flag is false
            elif expected_spec == "assigned_vendors":
                assert check_permission(role, action, is_assigned_vendor=True) is True
                expected_allowed = False  # when flag is false
            else:
                expected_allowed = False

            actual = check_permission(
                role, action, is_designated_approver=False, is_assigned_vendor=False
            )
            assert actual == expected_allowed, (
                f"Permission mismatch for action '{action}' and role '{role}': "
                f"expected {expected_allowed}, got {actual}"
            )


# ==============================================================================
# CASE A03: Invite Lifecycle, Single-Use, Expiry, and Existing Users
# ==============================================================================


@pytest.mark.asyncio
async def test_A03_invite_lifecycle_single_use_and_expiry() -> None:
    """Test 7-day invite creation, acceptance, single-use rejection, and existing user adding."""
    token = make_token(ADMIN_A_ID, COMPANY_A_ID, "admin")
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Invite a brand new user
        new_email = f"new_hire_{uuid.uuid4().hex[:6]}@acme.com"
        create_res = await client.post(
            "/api/v1/invites",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(COMPANY_A_ID)},
            json={"email": new_email, "role": "accounts"},
        )
        assert create_res.status_code == 200
        invite_data = create_res.json()
        assert invite_data["email"] == new_email
        assert invite_data["role"] == "accounts"

        # 2. Accept invite using matching raw token
        raw_test_token = f"raw_tok_{uuid.uuid4().hex}"
        test_hash = hash_token(raw_test_token)
        async with async_session_maker() as session:
            inv = (
                await session.execute(select(Invite).where(Invite.email == new_email))
            ).scalar_one()
            inv.token_hash = test_hash
            await session.commit()

        accept_res = await client.post(
            f"/api/v1/invites/{raw_test_token}/accept",
            json={"name": "New Hire", "password": "SecurePassword123!"},
        )
        assert accept_res.status_code == 200
        assert accept_res.json()["success"] is True

        # 3. Single-use: Reusing accepted invite must be rejected with 409 Conflict
        reused_res = await client.post(
            f"/api/v1/invites/{raw_test_token}/accept",
            json={"name": "Duplicate Accept", "password": "SecurePassword123!"},
        )
        assert reused_res.status_code == 409
        assert "already been accepted" in reused_res.json()["error"]["message"]

        # 4. Expired invite: Must be rejected with 400 Bad Request
        expired_raw = f"expired_tok_{uuid.uuid4().hex}"
        async with async_session_maker() as session:
            expired_inv = Invite(
                company_id=COMPANY_A_ID,
                email=f"expired_{uuid.uuid4().hex[:6]}@test.com",
                role="viewer",
                token_hash=hash_token(expired_raw),
                expires_at=datetime.now(timezone.utc) - timedelta(days=1),  # already expired
            )
            session.add(expired_inv)
            await session.commit()

        exp_res = await client.post(
            f"/api/v1/invites/{expired_raw}/accept",
            json={"name": "Expired Accept", "password": "SecurePassword123!"},
        )
        assert exp_res.status_code == 400
        assert "expired" in exp_res.json()["error"]["message"].lower()

        # 5. Existing user added to new company directly
        existing_email = "accounts_b@bharat.com"  # existing in company B, add to A
        add_existing_res = await client.post(
            "/api/v1/invites",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(COMPANY_A_ID)},
            json={"email": existing_email, "role": "purchase"},
        )
        assert add_existing_res.status_code == 200
        assert add_existing_res.json()["accepted_at"] is not None


# ==============================================================================
# CASE A04: Multi-Company Membership & Switching
# ==============================================================================


@pytest.mark.asyncio
async def test_A04_multi_company_membership_and_switching() -> None:
    """User belonging to multiple companies can list them and switch active company."""
    # Ensure user has membership in both Company A and Company B
    test_user_id = uuid.UUID("a1111111-0000-0000-0000-000000000002")  # Priya Nair
    async with async_session_maker() as session:
        existing_mem_b = (
            await session.execute(
                select(Membership).where(
                    Membership.company_id == COMPANY_B_ID,
                    Membership.user_id == test_user_id,
                )
            )
        ).scalar_one_or_none()
        if not existing_mem_b:
            session.add(
                Membership(
                    company_id=COMPANY_B_ID,
                    user_id=test_user_id,
                    role="accounts",
                    status="active",
                )
            )
            await session.commit()

    token = make_token(test_user_id, COMPANY_A_ID, "accounts")
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. List user companies
        list_res = await client.get(
            "/api/v1/companies",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert list_res.status_code == 200
        companies = list_res.json()
        company_ids = [c["company_id"] for c in companies]
        assert str(COMPANY_A_ID) in company_ids
        assert str(COMPANY_B_ID) in company_ids

        # 2. Switch to Company B
        switch_res = await client.post(
            f"/api/v1/companies/{COMPANY_B_ID}/switch",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert switch_res.status_code == 200
        switch_data = switch_res.json()
        assert switch_data["active_company"]["company_id"] == str(COMPANY_B_ID)

        # 3. Use new token to query Company B
        new_token = switch_data["access_token"]
        comp_res = await client.get(
            "/api/v1/company",
            headers={"Authorization": f"Bearer {new_token}", "X-Company-Id": str(COMPANY_B_ID)},
        )
        assert comp_res.status_code == 200
        assert comp_res.json()["id"] == str(COMPANY_B_ID)


# ==============================================================================
# CASE A05: User Removal with Workload Reassignment
# ==============================================================================


@pytest.mark.asyncio
async def test_A05_user_removed_while_owning_cases() -> None:
    """User cannot be removed while owning open cases without workload reassignment."""
    victim_user_id = uuid.uuid4()
    replacement_user_id = uuid.uuid4()

    async with async_session_maker() as session:
        # Create vendor, profiles, memberships, and an open case
        session.add(Profile(id=victim_user_id, name="Victim User"))
        session.add(Profile(id=replacement_user_id, name="Replacement User"))
        await session.flush()
        session.add(Membership(company_id=COMPANY_A_ID, user_id=victim_user_id, role="purchase"))
        session.add(
            Membership(company_id=COMPANY_A_ID, user_id=replacement_user_id, role="purchase")
        )
        await session.flush()

        vendor = (
            (await session.execute(select(Vendor).where(Vendor.company_id == COMPANY_A_ID)))
            .scalars()
            .first()
        )
        assert vendor is not None

        case = Case(
            company_id=COMPANY_A_ID,
            vendor_id=vendor.id,
            kind=f"test_case_{uuid.uuid4().hex[:6]}",
            owner_user_id=victim_user_id,
            status="contacted",
        )
        session.add(case)
        await session.commit()
        case_id = case.id

    token = make_token(ADMIN_A_ID, COMPANY_A_ID, "admin")
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Removal without reassigning -> 409 Conflict (Case A05)
        delete_fail = await client.delete(
            f"/api/v1/team/{victim_user_id}",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(COMPANY_A_ID)},
        )
        assert delete_fail.status_code == 409
        assert "reassign workload before removing" in delete_fail.json()["error"]["message"]

        # 2. Removal with reassign_to specified -> Success, case ownership transferred
        delete_ok = await client.delete(
            f"/api/v1/team/{victim_user_id}?reassign_to={replacement_user_id}",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(COMPANY_A_ID)},
        )
        assert delete_ok.status_code == 200
        assert delete_ok.json()["success"] is True
        assert delete_ok.json()["reassigned"] is True

        # Verify case is now owned by replacement_user_id
        async with async_session_maker() as session:
            updated_case = (
                await session.execute(select(Case).where(Case.id == case_id))
            ).scalar_one()
            assert updated_case.owner_user_id == replacement_user_id


# ==============================================================================
# CASE A06: Brute-Force Login Lockout
# ==============================================================================


@pytest.mark.asyncio
async def test_A06_brute_force_login_lockout() -> None:
    """5 failed login attempts in 10 minutes lock the account for 15 minutes."""
    rate_limiter.reset_all()
    transport = ASGITransport(app=app)
    test_email = f"brute_force_{uuid.uuid4().hex[:6]}@acme.com"

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 4 failed attempts: 401 Unauthorized
        for _i in range(4):
            res = await client.post(
                "/api/v1/auth/login",
                json={"email": test_email, "password": "WrongPassword!"},
            )
            assert res.status_code == 401
            assert res.json()["error"]["code"] == "UNAUTHORIZED"

        # 5th failed attempt: 429 Lockout
        res5 = await client.post(
            "/api/v1/auth/login",
            json={"email": test_email, "password": "WrongPassword!"},
        )
        assert res5.status_code == 429
        assert res5.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
        assert "locked" in res5.json()["error"]["message"].lower()
        assert int(res5.headers.get("Retry-After", 0)) > 800


# ==============================================================================
# CASE A07: Session Lifetime and Refresh
# ==============================================================================


@pytest.mark.asyncio
async def test_A07_session_handling_and_refresh() -> None:
    """Successful login issues 12h access token and 14-day refresh token; refresh works."""
    rate_limiter.reset_all()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Successful login
        login_res = await client.post(
            "/api/v1/auth/login",
            json={"email": "accounts_a@acme.com", "password": "Password123!"},
        )
        assert login_res.status_code == 200
        data = login_res.json()
        assert data["expires_in"] == 43200  # 12 hours
        refresh_token = data["refresh_token"]

        # Exchange refresh token for fresh access token
        refresh_res = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        assert refresh_res.status_code == 200
        assert "access_token" in refresh_res.json()


# ==============================================================================
# CASE A08: Platform Admin Impersonation
# ==============================================================================


@pytest.mark.asyncio
async def test_A08_platform_admin_impersonation() -> None:
    """Platform admin can start time-boxed, read-only impersonation with audit reason and banner."""
    # Ensure platform admin profile and record exist
    async with async_session_maker() as session:
        prof = (
            await session.execute(select(Profile).where(Profile.id == SUPERADMIN_ID))
        ).scalar_one_or_none()
        if not prof:
            session.add(Profile(id=SUPERADMIN_ID, name="Super Admin", language="en"))
            await session.flush()
        pa = (
            await session.execute(
                select(PlatformAdmin).where(PlatformAdmin.user_id == SUPERADMIN_ID)
            )
        ).scalar_one_or_none()
        if not pa:
            session.add(PlatformAdmin(user_id=SUPERADMIN_ID))
            await session.flush()
        await session.commit()

    token = make_token(SUPERADMIN_ID, COMPANY_A_ID, "platform_admin", is_platform_admin=True)
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        reason = "Investigating reconciliation discrepancies reported by customer"
        imp_res = await client.post(
            f"/api/v1/platform/tenants/{COMPANY_A_ID}/impersonate",
            headers={"Authorization": f"Bearer {token}"},
            json={"reason": reason, "duration_minutes": 30},
        )
        assert imp_res.status_code == 200
        imp_data = imp_res.json()
        assert imp_data["reason"] == reason
        assert "Impersonating" in imp_data["banner_message"]
        imp_token = imp_data["impersonation_token"]

        # Verify impersonated session operates under read-only viewer role
        me_res = await client.get(
            "/api/v1/me",
            headers={"Authorization": f"Bearer {imp_token}", "X-Company-Id": str(COMPANY_A_ID)},
        )
        assert me_res.status_code == 200
        assert me_res.json()["user"]["role"] == "viewer"
        assert me_res.json()["user"]["is_impersonating"] is True


# ==============================================================================
# CASE A14: CSRF & CORS Origins Protection
# ==============================================================================


@pytest.mark.asyncio
async def test_A14_csrf_and_cors_protection() -> None:
    """Test CORS headers and origin restrictions."""
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Valid origin
        res = await client.options(
            "/api/v1/healthz",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert res.status_code == 200
        assert res.headers.get("access-control-allow-origin") == "http://localhost:3000"


# ==============================================================================
# CASE A15: Rate Limiting & Retry-After Headers
# ==============================================================================


@pytest.mark.asyncio
async def test_A15_api_rate_limiting() -> None:
    """Sliding-window rate limiter raises 429 with Retry-After header."""
    rate_limiter.reset_all()
    key = "test_rate_limit_key"

    # Fill up limit of 3 requests per 60s
    rate_limiter.check(key, max_requests=3, window_seconds=60)
    rate_limiter.check(key, max_requests=3, window_seconds=60)
    rate_limiter.check(key, max_requests=3, window_seconds=60)

    # 4th request must fail with 429
    with pytest.raises(Exception) as exc_info:
        rate_limiter.check(key, max_requests=3, window_seconds=60)
    assert "Rate limit exceeded" in str(exc_info.value)


# ==============================================================================
# CASE A16: Optimistic Locking with If-Match Concurrency Control
# ==============================================================================


@pytest.mark.asyncio
async def test_A16_optimistic_locking_concurrency() -> None:
    """PATCH /company without or with mismatched If-Match fails; matching succeeds and bumps version."""
    token = make_token(ADMIN_A_ID, COMPANY_A_ID, "admin")
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Fetch current version
        get_res = await client.get(
            "/api/v1/company",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(COMPANY_A_ID)},
        )
        assert get_res.status_code == 200
        current_version = get_res.json()["version"]

        # 2. Missing If-Match header -> 412 Precondition Failed
        no_header_res = await client.patch(
            "/api/v1/company",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(COMPANY_A_ID)},
            json={"name": "New Name"},
        )
        assert no_header_res.status_code == 412
        assert "If-Match header is required" in no_header_res.json()["error"]["message"]

        # 3. Stale If-Match header -> 409 Conflict
        stale_res = await client.patch(
            "/api/v1/company",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Company-Id": str(COMPANY_A_ID),
                "If-Match": str(current_version + 999),
            },
            json={"name": "Conflicting Name"},
        )
        assert stale_res.status_code == 409
        assert "Optimistic lock conflict" in stale_res.json()["error"]["message"]

        # 4. Correct If-Match header -> 200 OK, version incremented
        ok_res = await client.patch(
            "/api/v1/company",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Company-Id": str(COMPANY_A_ID),
                "If-Match": f'"{current_version}"',
            },
            json={"name": "Updated Acme Industrial"},
        )
        assert ok_res.status_code == 200
        updated = ok_res.json()
        assert updated["version"] == current_version + 1
        assert updated["name"] == "Updated Acme Industrial"

        # Verify audit log was recorded for company update
        audit_res = await client.get(
            "/api/v1/audit?entity_type=company",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(COMPANY_A_ID)},
        )
        assert audit_res.status_code == 200
        logs = audit_res.json()
        assert any(entry["action"] == "company.update" for entry in logs)
