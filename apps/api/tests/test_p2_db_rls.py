"""
Database, Migrations, RLS, and Tenant Isolation Tests for Phase P2.
Owns Case IDs:
- A01: Cross-tenant isolation at repository and raw SQL RLS level.
- O02: Migration up and down verification on a populated database.
Also verifies append-only triggers, unique open-case constraint, and settings validation.
"""

import subprocess
import uuid
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError, IntegrityError

from app.core.gstin import make_valid_gstin
from app.core.settings_schema import CompanySettings
from app.db.models import (
    AuditLog,
    Case,
    ProofRecord,
    Vendor,
    WebhookEvent,
)
from app.db.repository import BaseRepository, TenantContext
from app.db.session import async_session_maker

COMPANY_A_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
COMPANY_B_ID = uuid.UUID("22222222-2222-2222-2222-222222222222")


# ==============================================================================
# CASE A01: Cross-Tenant Isolation (Repository & Raw SQL RLS)
# ==============================================================================


@pytest.mark.asyncio
async def test_A01_tenant_isolation_via_repository():
    """Case A01: User of Company A reads ZERO rows of Company B through BaseRepository."""
    async with async_session_maker() as session:
        ctx_a = TenantContext(company_id=COMPANY_A_ID)
        ctx_b = TenantContext(company_id=COMPANY_B_ID)

        repo_a = BaseRepository(Vendor, session, ctx_a)
        repo_b = BaseRepository(Vendor, session, ctx_b)

        # Company B vendors
        vendors_b = await repo_b.list_all()
        assert len(vendors_b) > 0, "Company B must have seeded vendors"
        sample_vendor_b = vendors_b[0]

        # Company A tries to get Company B's specific vendor by ID
        cross_read = await repo_a.get_by_id(sample_vendor_b.id)
        assert cross_read is None, "Company A repository must return None for Company B entity"

        # Company A list_all must contain only Company A vendors
        vendors_a = await repo_a.list_all()
        for v in vendors_a:
            assert v.company_id == COMPANY_A_ID, "Company A must never see Company B records"
            assert v.company_id != COMPANY_B_ID


@pytest.mark.asyncio
async def test_A01_tenant_isolation_via_raw_sql_rls():
    """Case A01: Raw SQL under RLS returns ZERO rows for cross-tenant query."""
    async with async_session_maker() as session:
        try:
            # Switch to application service_role to test non-superuser RLS enforcement
            await session.execute(text("SET ROLE service_role;"))

            # 1. Set session to Company A
            await session.execute(
                text("SELECT set_config('app.current_company_id', :cid, false);"),
                {"cid": str(COMPANY_A_ID)},
            )

            # Query all vendors through raw SQL (which hits Postgres RLS policies)
            result = await session.execute(
                text("SELECT id, company_id, name FROM vendors WHERE company_id = :b_id"),
                {"b_id": str(COMPANY_B_ID)},
            )
            rows = result.fetchall()
            assert len(rows) == 0, (
                f"RLS failed: Company A saw {len(rows)} rows belonging to Company B"
            )

            # Query companies table through RLS
            res_comp = await session.execute(
                text("SELECT id, name FROM companies WHERE id = :b_id"),
                {"b_id": str(COMPANY_B_ID)},
            )
            assert len(res_comp.fetchall()) == 0, (
                "RLS failed: Company A saw Company B company record"
            )
        finally:
            await session.execute(text("RESET ROLE;"))


@pytest.mark.asyncio
async def test_A01_tenant_isolation_across_tenant_tables():
    """Case A01: Verify RLS zero-row isolation across every tenant table."""
    tenant_tables = [
        "companies",
        "memberships",
        "vendors",
        "uploads",
        "books_invoices",
        "gstr2b_invoices",
        "recon_runs",
        "recon_decisions",
        "cases",
        "campaigns",
        "tasks",
        "messages",
        "calls",
        "templates",
        "holidays",
        "proof_records",
        "audit_logs",
    ]

    async with async_session_maker() as session:
        try:
            await session.execute(text("SET ROLE service_role;"))
            await session.execute(
                text("SELECT set_config('app.current_company_id', :cid, false);"),
                {"cid": str(COMPANY_A_ID)},
            )

            for tbl in tenant_tables:
                col = "id" if tbl == "companies" else "company_id"
                query = text(f"SELECT * FROM {tbl} WHERE {col} = :b_id")  # noqa: S608
                res = await session.execute(query, {"b_id": str(COMPANY_B_ID)})
                rows = res.fetchall()
                assert len(rows) == 0, (
                    f"Table '{tbl}' violated RLS isolation: returned {len(rows)} rows for Company B"
                )
        finally:
            await session.execute(text("RESET ROLE;"))


# ==============================================================================
# Append-Only Enforcement Tests (Revoked Privileges & Triggers)
# ==============================================================================


@pytest.mark.asyncio
async def test_append_only_audit_logs_rejects_update_and_delete():
    """Section 6.6 & 6.7: audit_logs must strictly reject UPDATE and DELETE."""
    async with async_session_maker() as session:
        # Create an audit log
        log_entry = AuditLog(
            company_id=COMPANY_A_ID,
            actor_type="user",
            actor_id="user_test_1",
            action="vendor.create",
            entity_type="vendor",
            entity_id="vend_123",
            before=None,
            after={"name": "Test Vendor"},
        )
        session.add(log_entry)
        await session.commit()
        log_id = log_entry.id

        # Attempt UPDATE -> must be rejected by trigger or revoked privileges
        with pytest.raises(DBAPIError) as exc_info:
            await session.execute(
                text("UPDATE audit_logs SET action = 'tampered' WHERE id = :id"),
                {"id": str(log_id)},
            )
            await session.commit()
        err_msg = str(exc_info.value).lower()
        assert "strictly append-only" in err_msg or "permission denied" in err_msg
        await session.rollback()

        # Attempt DELETE -> must be rejected by trigger or revoked privileges
        with pytest.raises(DBAPIError) as exc_info:
            await session.execute(
                text("DELETE FROM audit_logs WHERE id = :id"),
                {"id": str(log_id)},
            )
            await session.commit()
        err_msg = str(exc_info.value).lower()
        assert "strictly append-only" in err_msg or "permission denied" in err_msg
        await session.rollback()


@pytest.mark.asyncio
async def test_append_only_proof_records_rejects_modification():
    """Section 6.6 & 6.7: proof_records must strictly reject UPDATE and DELETE."""
    async with async_session_maker() as session:
        # Find a valid vendor and create a test case
        v_res = await session.execute(
            select(Vendor).where(Vendor.company_id == COMPANY_A_ID).limit(1)
        )
        vendor = v_res.scalars().first()
        assert vendor is not None

        case = Case(
            company_id=COMPANY_A_ID,
            kind="proof_test_kind",
            vendor_id=vendor.id,
            status="contacted",
        )
        session.add(case)
        await session.commit()
        case_id = case.id

        proof = ProofRecord(
            company_id=COMPANY_A_ID,
            case_id=case_id,
            ref_type="message",
            ref_id=uuid.uuid4(),
            payload_hash="a" * 64,
            record_hash="b" * 64,
        )
        session.add(proof)
        await session.commit()
        proof_id = proof.id

        # Attempt UPDATE
        with pytest.raises(DBAPIError) as exc_info:
            await session.execute(
                text("UPDATE proof_records SET record_hash = 'tampered' WHERE id = :id"),
                {"id": str(proof_id)},
            )
            await session.commit()
        err_msg = str(exc_info.value).lower()
        assert "strictly append-only" in err_msg or "permission denied" in err_msg
        await session.rollback()


@pytest.mark.asyncio
async def test_append_only_webhook_events_rejects_modification():
    """Section 6.5 & 6.7: webhook_events must strictly reject UPDATE and DELETE."""
    async with async_session_maker() as session:
        event = WebhookEvent(
            provider="whatsapp_gupshup",
            event_id=f"evt_{uuid.uuid4().hex[:8]}",
            signature_valid=True,
            payload={"event": "delivered"},
        )
        session.add(event)
        await session.commit()
        event_id = event.id

        with pytest.raises(DBAPIError) as exc_info:
            await session.execute(
                text("UPDATE webhook_events SET payload = '{}' WHERE id = :id"),
                {"id": str(event_id)},
            )
            await session.commit()
        err_msg = str(exc_info.value).lower()
        assert "strictly append-only" in err_msg or "permission denied" in err_msg
        await session.rollback()


# ==============================================================================
# Unique Open-Case Constraint Tests
# ==============================================================================


@pytest.mark.asyncio
async def test_unique_open_case_constraint_per_vendor_and_kind():
    """Section 6.5: exactly ONE open case per (company_id, vendor_id, kind)."""
    async with async_session_maker() as session:
        # Create a dedicated clean test vendor to avoid cascade effects
        test_pan = f"TEST{uuid.uuid4().hex[:5].upper()}Z"
        test_gstin = make_valid_gstin("27", test_pan[:10], "1")
        test_vendor = Vendor(
            company_id=COMPANY_A_ID,
            name="Unique Case Test Vendor",
            gstin=test_gstin,
            pan=test_pan[:10],
            state_code="27",
            status="active",
        )
        session.add(test_vendor)
        await session.commit()
        vendor_id = test_vendor.id

        # 1. Insert first open case -> SUCCESS
        case1 = Case(
            company_id=COMPANY_A_ID,
            kind="vendor_gst",
            vendor_id=vendor_id,
            status="contacted",
            itc_at_risk=Decimal("50000.00"),
        )
        session.add(case1)
        await session.commit()
        case1_id = case1.id

        # 2. Insert second open case for same vendor and kind -> FAILS unique constraint
        case2 = Case(
            company_id=COMPANY_A_ID,
            kind="vendor_gst",
            vendor_id=vendor_id,
            status="promised",
            itc_at_risk=Decimal("25000.00"),
        )
        session.add(case2)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()

        # 3. Resolve the first case
        await session.execute(
            text("UPDATE cases SET status = 'resolved' WHERE id = :id"),
            {"id": str(case1_id)},
        )
        await session.commit()

        # 4. Now inserting a new open case -> SUCCESS (since previous is resolved)
        case3 = Case(
            company_id=COMPANY_A_ID,
            kind="vendor_gst",
            vendor_id=vendor_id,
            status="contacted",
            itc_at_risk=Decimal("15000.00"),
        )
        session.add(case3)
        await session.commit()
        assert case3.id is not None


# ==============================================================================
# Company Settings Model Validation Tests
# ==============================================================================


def test_company_settings_defaults_and_ranges():
    """Section 8.0: Validate defaults and boundary values for CompanySettings."""
    # 1. Defaults
    cfg = CompanySettings()
    assert cfg.amount_tolerance_total == Decimal("1.00")
    assert cfg.taxable_value_tolerance == Decimal("1.00")
    assert cfg.inv_no_fuzzy_threshold == 0.90
    assert cfg.probable_match_date_window_days == 5
    assert cfg.look_back_window_months == 6
    assert cfg.default_reminder_gap_hours == 48
    assert cfg.max_attempts == 6
    assert len(cfg.escalation_ladder) == 6

    # 2. Out of range tolerance (> ₹10) -> ValidationError
    with pytest.raises(ValidationError):
        CompanySettings(amount_tolerance_total=Decimal("15.00"))

    # 3. Out of range fuzzy threshold (< 0.80) -> ValidationError
    with pytest.raises(ValidationError):
        CompanySettings(inv_no_fuzzy_threshold=0.50)

    # 4. Escalation ladder length mismatch with max_attempts -> ValidationError
    with pytest.raises(ValidationError) as exc:
        CompanySettings(
            max_attempts=4,
            escalation_ladder=["whatsapp", "email"],  # 2 != 4
        )
    assert "must match max_attempts" in str(exc.value)


# ==============================================================================
# CASE O02: Database Migration Up and Down on Populated Database
# ==============================================================================


def test_O02_migration_up_and_down_on_seeded_database():
    """Case O02: Verify Alembic downgrade and upgrade on populated database."""
    api_dir = Path(__file__).resolve().parent.parent
    alembic_bin = str(api_dir / ".venv" / "bin" / "alembic")
    psql_bin = "/opt/homebrew/opt/postgresql@16/bin/psql"

    # 1. Downgrade one revision
    p_down = subprocess.run(
        [alembic_bin, "downgrade", "-1"],
        cwd=str(api_dir),
        capture_output=True,
        text=True,
    )
    assert p_down.returncode == 0, f"Downgrade failed: {p_down.stderr}"

    # 2. Upgrade back to head
    p_up = subprocess.run(
        [alembic_bin, "upgrade", "head"],
        cwd=str(api_dir),
        capture_output=True,
        text=True,
    )
    assert p_up.returncode == 0, f"Upgrade failed: {p_up.stderr}"

    # 3. Re-apply RLS and triggers post-upgrade
    root_dir = api_dir.parent.parent
    p_rls = subprocess.run(
        [
            psql_bin,
            "-U",
            "postgres",
            "-d",
            "seventeen_itc",
            "-f",
            str(root_dir / "infra" / "sql" / "rls.sql"),
        ],
        capture_output=True,
        text=True,
    )
    assert p_rls.returncode == 0, f"Re-applying RLS failed: {p_rls.stderr}"

    p_grants = subprocess.run(
        [
            psql_bin,
            "-U",
            "postgres",
            "-d",
            "seventeen_itc",
            "-f",
            str(root_dir / "infra" / "sql" / "grants.sql"),
        ],
        capture_output=True,
        text=True,
    )
    assert p_grants.returncode == 0, f"Re-applying grants failed: {p_grants.stderr}"

    # 4. Re-run seeds
    p_seed = subprocess.run(
        [str(api_dir / ".venv" / "bin" / "python"), str(root_dir / "seeds" / "seed.py")],
        cwd=str(api_dir),
        capture_output=True,
        text=True,
    )
    assert p_seed.returncode == 0, f"Re-seeding failed: {p_seed.stderr}"
