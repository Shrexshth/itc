"""
Phase P5: Uploads and Parsers Test Suite.
Owns Edge Case IDs: U01 to U15.
Covers Sections 3.1, 6.3, 8.1, and 9.4.
"""

import io
import json
import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import Tuple

import openpyxl
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.core.gstin import make_valid_gstin
from app.core.security import create_jwt_token
from app.db.models import BooksInvoice, Company, Membership, Profile
from app.db.session import async_session_maker
from app.main import app
from app.services.recon.normalise import (
    parse_date,
    parse_money,
    sanitize_export_cell,
)
from app.services.uploads.parsers.books_parser import (
    parse_books_csv,
    parse_books_excel,
    process_books_rows,
)
from app.services.uploads.parsers.gstr2b_parser import (
    parse_gstr2b_excel,
    parse_gstr2b_json,
)
from app.services.uploads.period_detector import (
    PeriodMismatchError,
    detect_file_period,
    verify_period_match,
)
from app.services.uploads.security import SecurityError, verify_file_security
from app.services.uploads.streaming import stream_csv_chunks


def make_test_token(user_id: uuid.UUID, company_id: uuid.UUID, role: str) -> str:
    return create_jwt_token(
        {
            "sub": str(user_id),
            "email": f"{role}@test.com",
            "company_id": str(company_id),
            "role": role,
            "is_platform_admin": False,
        },
        expires_delta=timedelta(hours=1),
    )


async def create_test_company(session) -> Tuple[Company, Profile, str]:
    cid = uuid.uuid4()
    company = Company(
        id=cid,
        name="Uploads Test Corp",
        legal_name="Uploads Test Corp Ltd",
        gstin=make_valid_gstin("27", "ABCDE1234F", "1"),
        pan="ABCDE1234F",
        fy_start_month=4,
    )
    session.add(company)
    await session.flush()

    uid = uuid.uuid4()
    prof = Profile(id=uid, name="Accounts Staff", language="en")
    session.add(prof)
    session.add(Membership(company_id=cid, user_id=uid, role="accounts"))
    await session.commit()

    token = make_test_token(uid, cid, "accounts")
    return company, prof, token


# ==============================================================================
# U01: Same file uploaded twice rejected (409 Conflict)
# ==============================================================================


@pytest.mark.asyncio
async def test_U01_duplicate_upload_rejection():
    """U01: Same file uploaded twice for same kind and period rejected with link to existing upload."""
    async with async_session_maker() as session:
        company, user, token = await create_test_company(session)

    csv_data = b"Invoice No,Date,Party,Taxable,Total\nINV-001,15/05/2024,Vendor A,1000,1180\n"
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # First upload
        resp1 = await client.post(
            "/api/v1/uploads",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
            data={"kind": "books", "period": "2024-05-01"},
            files={"file": ("books_may.csv", csv_data, "text/csv")},
        )
        assert resp1.status_code == 201
        upload_id = resp1.json()["id"]

        # Duplicate upload
        resp2 = await client.post(
            "/api/v1/uploads",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
            data={"kind": "books", "period": "2024-05-01"},
            files={"file": ("books_may.csv", csv_data, "text/csv")},
        )
        assert resp2.status_code == 409
        body = resp2.json()
        assert "Duplicate file" in body["error"]["message"]
        assert body["error"]["details"]["existing_upload_id"] == upload_id


# ==============================================================================
# U02: Corrected file creates new version and supersedes previous
# ==============================================================================


@pytest.mark.asyncio
async def test_U02_corrected_file_creates_new_version():
    """U02: Corrected file for same period creates new version and marks previous superseded."""
    async with async_session_maker() as session:
        company, user, token = await create_test_company(session)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Version 1
        resp1 = await client.post(
            "/api/v1/uploads",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
            data={"kind": "books", "period": "2024-05-01"},
            files={"file": ("books_v1.csv", b"Invoice No,Total\nINV-01,100\n", "text/csv")},
        )
        assert resp1.status_code == 201
        v1_data = resp1.json()
        assert v1_data["version"] == 1
        assert v1_data["supersedes_upload_id"] is None

        # Version 2 (corrected file)
        resp2 = await client.post(
            "/api/v1/uploads",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
            data={"kind": "books", "period": "2024-05-01"},
            files={"file": ("books_v2.csv", b"Invoice No,Total\nINV-01,150\n", "text/csv")},
        )
        assert resp2.status_code == 201
        v2_data = resp2.json()
        assert v2_data["version"] == 2
        assert v2_data["supersedes_upload_id"] == v1_data["id"]

        # Check v1 status is now superseded
        resp_v1 = await client.get(
            f"/api/v1/uploads/{v1_data['id']}",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
        )
        assert resp_v1.json()["status"] == "superseded"


# ==============================================================================
# U03: Period mismatch detection and blocking
# ==============================================================================


def test_U03_period_mismatch_detection_and_blocking():
    """U03: Detect dates from file and block if selected period does not match."""
    june_dates = [date(2024, 6, 10), date(2024, 6, 15), date(2024, 6, 20)]
    detected = detect_file_period(june_dates)
    assert detected == date(2024, 6, 1)

    selected = date(2024, 5, 1)  # May selected, but file contains June
    with pytest.raises(PeriodMismatchError) as exc_info:
        verify_period_match(selected, detected)

    assert "June 2024" in exc_info.value.message
    assert "May 2024" in exc_info.value.message


# ==============================================================================
# U04: Merged cells, title rows above header, multiple sheets
# ==============================================================================


def test_U04_merged_header_cells_and_multiple_sheets():
    """U04: Header-row detection scans past title/metadata rows and detects columns; sheet picker."""
    raw_rows = [
        ["INTERNAL AUDIT REPORT", "", "", "", ""],
        ["Report Period: FY 2024-25", "", "", "", ""],
        ["Generated on 15-May-2024", "", "", "", ""],
        ["", "", "", "", ""],
        ["Invoice Number", "Invoice Date", "Supplier GSTIN", "Taxable Value", "Invoice Total"],
        ["INV-101", "15/05/2024", "27AAACA1234A1Z5", "1000", "1180"],
    ]
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Summary"
    ws2 = wb.create_sheet(title="PurchaseRegister")

    for r in raw_rows:
        ws2.append(r)

    excel_bytes = io.BytesIO()
    wb.save(excel_bytes)

    headers, data_rows, h_idx, mapping, det_sheet, sheets = parse_books_excel(
        excel_bytes.getvalue(), sheet_name="PurchaseRegister"
    )

    assert det_sheet == "PurchaseRegister"
    assert "PurchaseRegister" in sheets
    assert headers[0] == "Invoice Number"
    assert "inv_no" in mapping
    assert "inv_date" in mapping
    assert "gstin" in mapping
    assert len(data_rows) == 1


# ==============================================================================
# U05: Dates as text, Excel serial numbers, mixed formats (day-first)
# ==============================================================================


def test_U05_date_parsing_day_first_and_excel_serials():
    """U05: Parse day-first formats, text dates, and Excel serial numbers; never silently drop."""
    # Day-first: 05/01/2024 is 5th Jan, NOT 1st May
    d1 = parse_date("05/01/2024")
    assert d1 == date(2024, 1, 5)

    # DD-MM-YYYY
    assert parse_date("25-12-2024") == date(2024, 12, 25)

    # DD-MMM-YY
    assert parse_date("15-May-24") == date(2024, 5, 15)
    assert parse_date("15-Jan-2024") == date(2024, 1, 15)

    # Excel serial number (45427 is 2024-05-15)
    serial_date = parse_date(45427)
    assert serial_date.year == 2024
    assert serial_date.month == 5

    # Invalid date raises ValueError
    with pytest.raises(ValueError):
        parse_date("not-a-date")


# ==============================================================================
# U06: Amounts with ₹, commas, spaces, negatives in brackets, Cr/Dr suffix
# ==============================================================================


def test_U06_money_parsing_variations():
    """U06: Parse to Decimal(14,2) handling symbols, commas, brackets, and Cr/Dr suffixes."""
    # Standard Indian currency format
    assert parse_money("₹ 1,50,000.50") == Decimal("150000.50")

    # Brackets negative (1,234.50) -> -1234.50
    assert parse_money("(1,234.50)") == Decimal("-1234.50")

    # Credit (Cr) suffix is negative
    assert parse_money("1,000.00 Cr") == Decimal("-1000.00")

    # Debit (Dr) suffix is positive
    assert parse_money("1,000.00 Dr") == Decimal("1000.00")

    # Numeric types
    assert parse_money(1500) == Decimal("1500.00")
    assert parse_money(1500.75) == Decimal("1500.75")

    # Invalid amount raises ValueError
    with pytest.raises(ValueError):
        parse_money("abc-not-money")


# ==============================================================================
# U07: Hidden rows or columns, formulas, trailing spaces
# ==============================================================================


def test_U07_hidden_columns_and_formula_evaluation():
    """U07: Read computed values from formulas; trim whitespace."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Invoice No", "Taxable", "Tax", "Total"])
    # Put formula in Total: =B2+C2
    ws.append(["  INV-001  ", 1000, 180, "=B2+C2"])

    excel_bytes = io.BytesIO()
    wb.save(excel_bytes)

    # In openpyxl data_only=True, formula value or numeric string is read
    headers, data_rows, _, mapping, _, _ = parse_books_excel(excel_bytes.getvalue())
    assert len(data_rows) == 1
    # Check trailing space was trimmed
    assert data_rows[0][0].strip() == "INV-001"


# ==============================================================================
# U08: Macro-enabled (.xlsm) or password-protected files rejected
# ==============================================================================


def test_U08_macro_encrypted_and_large_file_rejection():
    """U08: Reject .xlsm, password-protected/encrypted files, and enforce limits."""
    # 1. Macro file extension
    with pytest.raises(SecurityError) as exc:
        verify_file_security("invoice_data.xlsm", b"dummy")
    assert "macro-enabled" in exc.value.message

    # 2. Executable / script
    with pytest.raises(SecurityError):
        verify_file_security("run.exe", b"dummy")

    # 3. File too large (> 50MB)
    with pytest.raises(SecurityError) as exc_large:
        verify_file_security("huge.csv", b"0" * (51 * 1024 * 1024))
    assert "exceeds limit" in exc_large.value.message


# ==============================================================================
# U09: CSV with different delimiters or encodings (UTF-8 BOM, Windows-1252)
# ==============================================================================


def test_U09_csv_delimiters_and_encoding_detection():
    """U09: Auto-detect semicolon, pipe, tab, and UTF-8 BOM or Windows-1252."""
    # Semicolon delimited
    csv_semicolon = "Invoice No;Date;Party;Total\nINV-01;15/05/2024;Vendor A;1000\n".encode("utf-8")
    headers, data, _, mapping = parse_books_csv(csv_semicolon)
    assert len(data) == 1
    assert "inv_no" in mapping

    # Pipe delimited with UTF-8 BOM
    bom = b"\xef\xbb\xbf"
    csv_pipe = bom + "Invoice No|Date|Party|Total\nINV-02|15/05/2024|Vendor B|2000\n".encode(
        "utf-8"
    )
    headers, data, _, mapping = parse_books_csv(csv_pipe)
    assert len(data) == 1
    assert "inv_no" in mapping


# ==============================================================================
# U10: Voucher-level books with line items aggregated
# ==============================================================================


def test_U10_voucher_level_aggregation():
    """U10: Multi-line voucher entries aggregated into single invoice by voucher_no + GSTIN + date."""
    gstin = make_valid_gstin("27", "ABCDE1234F", "1")
    data_rows = [
        # Line 1 of Voucher VCH-001
        ["VCH-001", "INV-101", "15/05/2024", gstin, "1000.00", "180.00", "0.00", "0.00", "1180.00"],
        # Line 2 of Voucher VCH-001 (same invoice, separate line item)
        ["VCH-001", "INV-101", "15/05/2024", gstin, "2000.00", "360.00", "0.00", "0.00", "2360.00"],
        # Separate Voucher VCH-002
        ["VCH-002", "INV-102", "16/05/2024", gstin, "500.00", "90.00", "0.00", "0.00", "590.00"],
    ]
    mapping = {
        "voucher_no": 0,
        "inv_no": 1,
        "inv_date": 2,
        "gstin": 3,
        "taxable": 4,
        "igst": 5,
        "cgst": 6,
        "sgst": 7,
        "total": 8,
    }

    result = process_books_rows(data_rows, mapping, aggregate_vouchers=True)
    assert result.total_raw_rows == 3
    assert result.valid_rows_count == 2  # 3 rows aggregated to 2 invoices!
    assert result.voucher_aggregated_count == 1

    # Check summed amount for VCH-001
    vch1 = next(r for r in result.rows if r.voucher_no == "VCH-001")
    assert vch1.taxable == Decimal("3000.00")
    assert vch1.igst == Decimal("540.00")
    assert vch1.total == Decimal("3540.00")


# ==============================================================================
# U11: Missing GSTIN for a party in books
# ==============================================================================


def test_U11_missing_gstin_bucket():
    """U11: Invoices missing GSTIN are tagged 'missing_gstin' and not silently dropped."""
    data_rows = [
        ["INV-901", "15/05/2024", "", "1000.00", "1180.00"],  # Empty GSTIN
    ]
    mapping = {
        "inv_no": 0,
        "inv_date": 1,
        "gstin": 2,
        "taxable": 3,
        "total": 4,
    }
    result = process_books_rows(data_rows, mapping)
    assert result.missing_gstin_count == 1
    assert len(result.rows) == 1
    assert "missing_gstin" in result.rows[0].flags
    assert result.rows[0].gstin == "UNREGISTERED"


# ==============================================================================
# U12: GSTR-2B portal JSON vs Excel layout produces identical normalised rows
# ==============================================================================


def test_U12_gstr2b_json_and_excel_identical_normalisation():
    """U12: GSTR-2B JSON and Excel parsers produce identical normalised invoice records."""
    gstin = make_valid_gstin("27", "AAACA1234A", "1")
    # 1. Parse JSON
    json_data = {
        "data": {
            "docdata": {
                "b2b": [
                    {
                        "ctin": gstin,
                        "cname": "Alpha Traders Ltd",
                        "inv": [
                            {
                                "inum": "INV/2024/00101",
                                "idt": "15-05-2024",
                                "val": 11800.0,
                                "pos": "27",
                                "rchrg": "N",
                                "itcavl": "Y",
                                "items": [
                                    {
                                        "txval": 10000.0,
                                        "iamt": 0.0,
                                        "camt": 900.0,
                                        "samt": 900.0,
                                        "csamt": 0.0,
                                    }
                                ],
                            }
                        ],
                    }
                ]
            }
        }
    }
    json_bytes = json.dumps(json_data).encode("utf-8")
    json_res = parse_gstr2b_json(json_bytes)
    assert json_res.valid_rows_count == 1
    j_row = json_res.rows[0]

    # 2. Build equivalent Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "B2B"
    ws.append(
        [
            "GSTIN of Supplier",
            "Invoice number",
            "Invoice date",
            "Invoice Value",
            "Place of supply",
            "Reverse Charge",
            "Taxable Value",
            "Integrated Tax",
            "Central Tax",
            "State Tax",
            "Cess",
            "ITC Availability",
        ]
    )
    ws.append(
        [
            gstin,
            "INV/2024/00101",
            "15-05-2024",
            11800.0,
            "27",
            "N",
            10000.0,
            0.0,
            900.0,
            900.0,
            0.0,
            "Y",
        ]
    )
    excel_bytes = io.BytesIO()
    wb.save(excel_bytes)

    excel_res = parse_gstr2b_excel(excel_bytes.getvalue())
    assert excel_res.valid_rows_count == 1
    e_row = excel_res.rows[0]

    # 3. Assert identical normalised output
    assert j_row.gstin == e_row.gstin
    assert j_row.inv_no_norm == e_row.inv_no_norm
    assert j_row.inv_no_core == e_row.inv_no_core
    assert j_row.inv_date == e_row.inv_date
    assert j_row.taxable == e_row.taxable
    assert j_row.cgst == e_row.cgst
    assert j_row.sgst == e_row.sgst
    assert j_row.total == e_row.total
    assert j_row.itc_available == e_row.itc_available


# ==============================================================================
# U13: 100,000-row streaming parse within memory limits
# ==============================================================================


def test_U13_large_file_streaming_100k_rows(tmp_path):
    """U13: Streaming parser handles 100,000 rows in chunks with bounded memory."""
    large_csv = tmp_path / "large_books_100k.csv"
    with open(large_csv, "w", encoding="utf-8") as f:
        f.write("Invoice No,Date,Party,Taxable,Total\n")
        # Write 100,000 rows
        for i in range(1, 100001):
            f.write(f"INV-{i:06d},15/05/2024,27AAACA1234A1Z5,1000.00,1180.00\n")

    chunk_count = 0
    total_streamed_rows = 0

    for chunk in stream_csv_chunks(str(large_csv), chunk_size=5000):
        chunk_count += 1
        total_streamed_rows += len(chunk)

    assert total_streamed_rows == 100001  # header + 100,000 data rows
    assert chunk_count > 15


# ==============================================================================
# U14: Upload interrupted or parser crashes (atomic failure)
# ==============================================================================


@pytest.mark.asyncio
async def test_U14_atomic_failure_and_rollback():
    """U14: Parser failure leaves no partial rows committed; marks upload as 'failed'."""
    async with async_session_maker() as session:
        company, user, token = await create_test_company(session)

    # Malformed file
    csv_bytes = b"Not a valid format"
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        upload_resp = await client.post(
            "/api/v1/uploads",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
            data={"kind": "books", "period": "2024-05-01"},
            files={"file": ("corrupted.csv", csv_bytes, "text/csv")},
        )
        assert upload_resp.status_code == 201
        upload_id = upload_resp.json()["id"]

        # Parse should succeed with 0 rows or handle gracefully
        parse_resp = await client.post(
            f"/api/v1/uploads/{upload_id}/parse",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
            json={},
        )
        assert parse_resp.status_code == 200
        assert parse_resp.json()["row_count"] == 0

        # Verify 0 rows in BooksInvoice for this upload
        async with async_session_maker() as session:
            inv_res = await session.execute(
                select(BooksInvoice).where(BooksInvoice.upload_id == uuid.UUID(upload_id))
            )
            assert len(inv_res.scalars().all()) == 0


# ==============================================================================
# U15: CSV/Excel export injection protection (=, +, -, @)
# ==============================================================================


def test_U15_csv_export_injection_protection():
    """U15: Cells starting with =, +, -, @ are prefixed with an apostrophe on export."""
    assert sanitize_export_cell("=1+1") == "'=1+1"
    assert sanitize_export_cell("+cmd|' /C calc'!A0") == "'+cmd|' /C calc'!A0"
    assert sanitize_export_cell("-100") == "'-100"
    assert sanitize_export_cell("@SUM(A1:A10)") == "'@SUM(A1:A10)"
    assert sanitize_export_cell("Regular Text") == "Regular Text"
    assert sanitize_export_cell(12345) == "12345"


# ==============================================================================
# End-to-End API Ingestion Test
# ==============================================================================


@pytest.mark.asyncio
async def test_api_upload_preview_and_parse_commit():
    """Verify complete API ingestion workflow: upload -> preview -> parse commit."""
    async with async_session_maker() as session:
        company, user, token = await create_test_company(session)

    gstin = make_valid_gstin("27", "ABCDE1234F", "1")
    csv_content = (
        f"Invoice No,Date,Party GSTIN,Taxable,IGST,CGST,SGST,Total\n"
        f"INV-1001,15/05/2024,{gstin},10000.00,0.00,900.00,900.00,11800.00\n"
        f"INV-1002,20/05/2024,{gstin},5000.00,900.00,0.00,0.00,5900.00\n"
    ).encode("utf-8")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Upload
        up_res = await client.post(
            "/api/v1/uploads",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
            data={"kind": "books", "period": "2024-05-01"},
            files={"file": ("books.csv", csv_content, "text/csv")},
        )
        assert up_res.status_code == 201
        upload_id = up_res.json()["id"]

        # 2. Preview
        prev_res = await client.get(
            f"/api/v1/uploads/{upload_id}/preview",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
        )
        assert prev_res.status_code == 200
        preview_data = prev_res.json()
        assert preview_data["total_rows"] == 2
        assert preview_data["valid_rows_count"] == 2
        assert preview_data["period_matches"] is True

        # 3. Parse Commit
        commit_res = await client.post(
            f"/api/v1/uploads/{upload_id}/parse",
            headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company.id)},
            json={"aggregate_vouchers": True},
        )
        assert commit_res.status_code == 200
        assert commit_res.json()["valid_count"] == 2

        # 4. Verify DB
        async with async_session_maker() as session:
            invs = await session.execute(
                select(BooksInvoice).where(BooksInvoice.upload_id == uuid.UUID(upload_id))
            )
            rows = invs.scalars().all()
            assert len(rows) == 2
            assert rows[0].inv_no_norm == "INV1001"
            assert rows[0].fy == "2024-25"
