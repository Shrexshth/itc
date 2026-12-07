"""
Phase P7 Integration Tests: Reconciliation Job, Results API, Review Queue,
Decision Persistence (R33), Revised 2B Diff (R34), Server-side Pagination (R36),
Dry-run Mode (R40), Corrected Re-upload (U02), Export Injection Protection (U15),
and RBAC/Tenant Isolation.
"""

import io
import json
import uuid
from decimal import Decimal
from typing import Tuple

import openpyxl
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.core.gstin import make_valid_gstin
from app.core.security import create_jwt_token
from app.db.models import (
    AuditLog,
    Company,
    Membership,
    Profile,
    ReconRun,
)
from app.db.session import async_session_maker
from app.main import app


def _make_token(user_id: uuid.UUID, company_id: uuid.UUID, role: str) -> str:
    return create_jwt_token(
        {
            "sub": str(user_id),
            "email": f"{role}_{str(user_id)[:6]}@test.com",
            "company_id": str(company_id),
            "role": role,
            "is_platform_admin": False,
        }
    )


async def _setup_tenant(
    session,
    role: str = "accounts",
) -> Tuple[Company, Profile, str]:
    comp_id = uuid.uuid4()
    user_id = uuid.uuid4()
    pan = "AAACW5544K"
    gstin = make_valid_gstin("27", pan, "1")

    company = Company(
        id=comp_id,
        name=f"P7 Test Co {str(comp_id)[:6]}",
        legal_name=f"P7 Test Co {str(comp_id)[:6]} Pvt Ltd",
        gstin=gstin,
        pan=pan,
        fy_start_month=4,
        settings={},
    )
    user = Profile(
        id=user_id,
        name="P7 Tester",
        language="en",
    )
    membership = Membership(
        company_id=comp_id,
        user_id=user_id,
        role=role,
    )
    session.add_all([company, user, membership])
    await session.flush()
    token = _make_token(user.id, company.id, role)
    return company, user, token


def _make_g2b_json(invoices: list[dict]) -> bytes:
    by_ctin: dict[str, list[dict]] = {}
    for inv in invoices:
        ctin = inv["gstin"]
        by_ctin.setdefault(ctin, []).append(
            {
                "inum": inv["inum"],
                "idt": inv["dt"],
                "val": inv["val"],
                "pos": "27",
                "rev": "N",
                "itcavl": "Y",
                "items": [
                    {
                        "txval": inv["txval"],
                        "igst": inv.get("igst", 0.0),
                        "iamt": inv.get("igst", 0.0),
                        "camt": inv.get("cgst", 0.0),
                        "samt": inv.get("sgst", 0.0),
                        "csamt": 0.0,
                    }
                ],
            }
        )
    payload = {
        "data": {
            "rtnprd": "052024",
            "docdata": {
                "b2b": [
                    {"ctin": ctin, "trdnm": "Test Vendor", "inv": invs}
                    for ctin, invs in by_ctin.items()
                ]
            },
        }
    }
    return json.dumps(payload).encode("utf-8")


async def _upload_and_parse(
    client: AsyncClient,
    headers: dict,
    kind: str,
    period: str,
    filename: str,
    content: bytes,
) -> str:
    mime = "application/json" if filename.endswith(".json") else "text/csv"
    up_res = await client.post(
        "/api/v1/uploads",
        headers=headers,
        data={"kind": kind, "period": period},
        files={"file": (filename, content, mime)},
    )
    assert up_res.status_code == 201, up_res.text
    upload_id = up_res.json()["id"]

    parse_res = await client.post(
        f"/api/v1/uploads/{upload_id}/parse",
        headers=headers,
        json={"aggregate_vouchers": True},
    )
    assert parse_res.status_code == 200, parse_res.text
    return upload_id


@pytest.mark.asyncio
async def test_P7_e2e_recon_dry_run_R40_and_persist() -> None:
    """R40: Dry-run returns summary/results without DB writes; real run persists atomically with audit."""
    async with async_session_maker() as session:
        company, user, token = await _setup_tenant(session, role="accounts")
        await session.commit()

    gstin_v1 = make_valid_gstin("27", "AABCV1111K", "1")
    books_csv = (
        "Supplier GSTIN,Invoice No,Invoice Date,Taxable Value,CGST,SGST,IGST,Total\n"
        f"{gstin_v1},INV-001,10/05/2024,10000.00,900.00,900.00,0.00,11800.00\n"
        f"{gstin_v1},=CMD_INJECT,12/05/2024,5000.00,450.00,450.00,0.00,5900.00\n"
    ).encode("utf-8")
    g2b_json = _make_g2b_json(
        [
            {
                "gstin": gstin_v1,
                "inum": "INV-001",
                "dt": "10-05-2024",
                "txval": 10000.00,
                "cgst": 900.00,
                "sgst": 900.00,
                "val": 11800.00,
            }
        ]
    )

    headers = {"Authorization": f"Bearer {token}"}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        b_id = await _upload_and_parse(
            client, headers, "books", "2024-05-01", "books.csv", books_csv
        )
        g_id = await _upload_and_parse(
            client, headers, "gstr2b", "2024-05-01", "g2b.json", g2b_json
        )

        # 1. Dry-run (R40)
        dry_res = await client.post(
            "/api/v1/recon/runs",
            headers=headers,
            json={
                "period": "2024-05-01",
                "books_upload_id": b_id,
                "gstr2b_upload_id": g_id,
                "dry_run": True,
            },
        )
        assert dry_res.status_code == 201, dry_res.text
        dry_data = dry_res.json()
        assert dry_data["dry_run"] is True
        assert dry_data["status"] == "dry_run"
        assert dry_data["summary"]["matched"] == 1
        assert dry_data["summary"]["missing_in_2b"] == 1

        # Verify no ReconRun persisted for company during dry-run
        async with async_session_maker() as check_sess:
            runs = (
                (
                    await check_sess.execute(
                        select(ReconRun).where(ReconRun.company_id == company.id)
                    )
                )
                .scalars()
                .all()
            )
            assert len(runs) == 0

        # 2. Real run
        run_res = await client.post(
            "/api/v1/recon/runs",
            headers=headers,
            json={
                "period": "2024-05-01",
                "books_upload_id": b_id,
                "gstr2b_upload_id": g_id,
                "dry_run": False,
            },
        )
        assert run_res.status_code == 201, run_res.text
        run_data = run_res.json()
        run_id = run_data["id"]
        assert run_data["dry_run"] is False
        assert run_data["summary"]["matched"] == 1
        assert run_data["summary"]["missing_in_2b"] == 1

        # 3. Server-side pagination, search, and group_by_vendor (R36)
        res_page = await client.get(
            f"/api/v1/recon/runs/{run_id}/results?category=missing_in_2b&group_by_vendor=true&page=1&page_size=10",
            headers=headers,
        )
        assert res_page.status_code == 200
        page_json = res_page.json()
        assert page_json["total"] == 1
        assert len(page_json["grouped_by_vendor"]) == 1
        assert Decimal(page_json["grouped_by_vendor"][0]["total_itc"]) == Decimal("900.00")

        # 4. Excel Export with U15 injection protection
        exp_res = await client.get(f"/api/v1/recon/runs/{run_id}/export", headers=headers)
        assert exp_res.status_code == 200
        wb = openpyxl.load_workbook(io.BytesIO(exp_res.content))
        ws = wb.active
        assert ws is not None
        exported_inv_nos = [ws.cell(row=r, column=8).value for r in range(2, ws.max_row + 1)]
        assert "'=CMD_INJECT" in exported_inv_nos

        # 5. Audit log recorded
        async with async_session_maker() as check_sess:
            audits = (
                (
                    await check_sess.execute(
                        select(AuditLog).where(
                            AuditLog.company_id == company.id,
                            AuditLog.action == "recon.run.completed",
                        )
                    )
                )
                .scalars()
                .all()
            )
            assert len(audits) == 1


@pytest.mark.asyncio
async def test_P7_decision_persistence_R33_undo_and_U02_rerun_diff_R34() -> None:
    """R33, R34, U02: Human decisions persist across corrected re-upload; undo reverts; R34 diff tracks changes."""
    async with async_session_maker() as session:
        company, user, token = await _setup_tenant(session, role="admin")
        await session.commit()

    gstin_v = make_valid_gstin("27", "AABCV2222K", "1")
    # Probable pair: Books "BILL-999" vs 2B "REF-888" same amount & date -> Pass 3 probable
    books_v1 = (
        "Supplier GSTIN,Invoice No,Invoice Date,Taxable Value,CGST,SGST,IGST,Total\n"
        f"{gstin_v},BILL-999,10/05/2024,10000.00,900.00,900.00,0.00,11800.00\n"
        f"{gstin_v},INV-MISSING,12/05/2024,2000.00,180.00,180.00,0.00,2360.00\n"
    ).encode("utf-8")
    g2b_v1 = _make_g2b_json(
        [
            {
                "gstin": gstin_v,
                "inum": "REF-888",
                "dt": "10-05-2024",
                "txval": 10000.00,
                "cgst": 900.00,
                "sgst": 900.00,
                "val": 11800.00,
            }
        ]
    )

    headers = {"Authorization": f"Bearer {token}"}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        b_id_1 = await _upload_and_parse(
            client, headers, "books", "2024-05-01", "books_v1.csv", books_v1
        )
        g_id_1 = await _upload_and_parse(
            client, headers, "gstr2b", "2024-05-01", "g2b_v1.json", g2b_v1
        )

        r1 = (
            await client.post(
                "/api/v1/recon/runs",
                headers=headers,
                json={
                    "period": "2024-05-01",
                    "books_upload_id": b_id_1,
                    "gstr2b_upload_id": g_id_1,
                },
            )
        ).json()
        assert r1["summary"]["probable"] == 1
        assert r1["summary"]["missing_in_2b"] == 1

        # Fetch review queue
        rev_q = (await client.get("/api/v1/recon/review", headers=headers)).json()
        assert len(rev_q) == 1
        res_id = rev_q[0]["id"]

        # Submit decision 'match' -> undo -> resubmit 'match'
        d1 = await client.post(
            f"/api/v1/recon/results/{res_id}/decision",
            headers=headers,
            json={"decision": "match", "reason": "Confirmed with vendor"},
        )
        assert d1.status_code == 200
        assert d1.json()["review_status"] == "confirmed"

        undo_res = await client.post(f"/api/v1/recon/results/{res_id}/undo", headers=headers)
        assert undo_res.status_code == 200
        assert undo_res.json()["review_status"] == "pending"

        d2 = await client.post(
            f"/api/v1/recon/results/{res_id}/decision",
            headers=headers,
            json={"decision": "match", "reason": "Re-confirmed"},
        )
        assert d2.status_code == 200

        # U02: Corrected 2B v2 uploaded (now includes INV-MISSING)
        g2b_v2 = _make_g2b_json(
            [
                {
                    "gstin": gstin_v,
                    "inum": "REF-888",
                    "dt": "10-05-2024",
                    "txval": 10000.00,
                    "cgst": 900.00,
                    "sgst": 900.00,
                    "val": 11800.00,
                },
                {
                    "gstin": gstin_v,
                    "inum": "INV-MISSING",
                    "dt": "12-05-2024",
                    "txval": 2000.00,
                    "cgst": 180.00,
                    "sgst": 180.00,
                    "val": 2360.00,
                },
            ]
        )
        g_id_2 = await _upload_and_parse(
            client, headers, "gstr2b", "2024-05-01", "g2b_v2.json", g2b_v2
        )

        r2 = (
            await client.post(
                "/api/v1/recon/runs",
                headers=headers,
                json={
                    "period": "2024-05-01",
                    "books_upload_id": b_id_1,
                    "gstr2b_upload_id": g_id_2,
                },
            )
        ).json()
        # R33: BILL-999 <-> REF-888 is now matched (not probable!) because human decision persisted!
        assert r2["summary"]["probable"] == 0
        assert r2["summary"]["matched"] == 2
        assert r2["summary"]["missing_in_2b"] == 0

        # R34: Diff between run 2 and run 1
        diff_res = await client.get(f"/api/v1/recon/runs/{r2['id']}/diff", headers=headers)
        assert diff_res.status_code == 200
        diff_json = diff_res.json()
        assert diff_json["previous_run_id"] == r1["id"]
        assert diff_json["newly_matched"] == 2
        assert diff_json["resolved_count"] == 2


@pytest.mark.asyncio
async def test_P7_permissions_and_tenant_isolation() -> None:
    """Viewer/Purchase can read results/review but get 403 on run & decision; cross-tenant gets 404."""
    async with async_session_maker() as session:
        comp_a, _, tok_admin = await _setup_tenant(session, role="admin")
        user_v = Profile(
            id=uuid.uuid4(),
            name="Viewer",
            language="en",
        )
        session.add(user_v)
        await session.flush()
        session.add(Membership(company_id=comp_a.id, user_id=user_v.id, role="viewer"))
        tok_viewer = _make_token(user_v.id, comp_a.id, "viewer")

        comp_b, _, tok_b = await _setup_tenant(session, role="admin")
        await session.commit()

    gstin_v = make_valid_gstin("27", "AABCV3333K", "1")
    books_csv = (
        "Supplier GSTIN,Invoice No,Invoice Date,Taxable Value,CGST,SGST,IGST,Total\n"
        f"{gstin_v},BILL-1,10/05/2024,1000.00,90.00,90.00,0.00,1180.00\n"
    ).encode("utf-8")
    g2b_json = _make_g2b_json(
        [
            {
                "gstin": gstin_v,
                "inum": "REF-2",
                "dt": "10-05-2024",
                "txval": 1000.00,
                "cgst": 90.00,
                "sgst": 90.00,
                "val": 1180.00,
            }
        ]
    )

    h_admin = {"Authorization": f"Bearer {tok_admin}"}
    h_viewer = {"Authorization": f"Bearer {tok_viewer}"}
    h_b = {"Authorization": f"Bearer {tok_b}"}

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        b_id = await _upload_and_parse(client, h_admin, "books", "2024-05-01", "b.csv", books_csv)
        g_id = await _upload_and_parse(client, h_admin, "gstr2b", "2024-05-01", "g.json", g2b_json)

        # Viewer cannot launch recon run
        v_run = await client.post(
            "/api/v1/recon/runs",
            headers=h_viewer,
            json={"period": "2024-05-01", "books_upload_id": b_id, "gstr2b_upload_id": g_id},
        )
        assert v_run.status_code == 403

        # Admin launches run
        r_res = await client.post(
            "/api/v1/recon/runs",
            headers=h_admin,
            json={"period": "2024-05-01", "books_upload_id": b_id, "gstr2b_upload_id": g_id},
        )
        assert r_res.status_code == 201
        run_id = r_res.json()["id"]

        # Viewer can read results & review queue
        assert (
            await client.get(f"/api/v1/recon/runs/{run_id}/results", headers=h_viewer)
        ).status_code == 200
        rev_items = (await client.get("/api/v1/recon/review", headers=h_viewer)).json()
        assert len(rev_items) == 1
        res_id = rev_items[0]["id"]

        # Viewer cannot submit decision (403)
        v_dec = await client.post(
            f"/api/v1/recon/results/{res_id}/decision",
            headers=h_viewer,
            json={"decision": "match"},
        )
        assert v_dec.status_code == 403

        # Company B cannot access Company A run or result (404)
        assert (await client.get(f"/api/v1/recon/runs/{run_id}", headers=h_b)).status_code == 404
        assert (
            await client.post(
                f"/api/v1/recon/results/{res_id}/decision",
                headers=h_b,
                json={"decision": "match"},
            )
        ).status_code == 404
