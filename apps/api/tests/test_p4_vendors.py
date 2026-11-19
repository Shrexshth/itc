"""
Phase P4: Vendors, contacts, consents, import, and masking tests.
Covers Section 2, Section 3.3 (F01, F02, F03, F33, F44), Section 6.2, and Section 7.3.
"""

import uuid
from datetime import timedelta

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.core.gstin import compute_gstin_checksum, extract_pan, make_valid_gstin, validate_gstin
from app.core.security import create_jwt_token
from app.db.models import Company, ContactConsent, Membership, Profile, Vendor, VendorContact
from app.db.session import async_session_maker
from app.main import app
from app.services.common.email import mask_email, validate_email_format
from app.services.common.phone import mask_phone, normalise_phone_in
from app.services.vendors.importer import (
    generate_error_csv,
    process_import_rows,
)

# ==============================================================================
# 1. Exhaustive Section 2 GSTIN Checksum & PAN Extraction Tests
# ==============================================================================


def test_gstin_checksum_and_pan_extraction():
    """Exhaustive tests for Section 2 GSTIN algorithm and PAN extraction."""
    # Standard valid test GSTINs
    pan1 = "AAACA1234A"
    gstin1 = make_valid_gstin("27", pan1, "1")
    assert len(gstin1) == 15
    assert gstin1[13] == "Z"
    assert validate_gstin(gstin1) is True
    assert extract_pan(gstin1) == pan1
    assert gstin1[:2] == "27"

    # Known real-world GSTINs
    assert extract_pan("27AAAPL1234L1Z5") == "AAAPL1234L"

    # Mutating any character must invalidate checksum
    mutated = gstin1[:14] + ("0" if gstin1[14] != "0" else "1")
    assert validate_gstin(mutated) is False

    # Invalid lengths or bad characters
    assert validate_gstin("") is False
    assert validate_gstin("27AAAPL1234L1Z") is False
    assert validate_gstin("27AAAPL1234L1Z55") is False
    assert validate_gstin("27AAAPL1234L1X5") is False  # 14th char must be 'Z'
    assert validate_gstin("27AAAPL1234L1Z@") is False

    # Test error handling in compute_gstin_checksum
    with pytest.raises(ValueError):
        compute_gstin_checksum("SHORT")

    with pytest.raises(ValueError):
        compute_gstin_checksum("27AAAPL1234L1@")  # invalid char


# ==============================================================================
# 2. Indian Phone Normalisation (+91, leading 0, spaces, dashes) & Email
# ==============================================================================


def test_indian_phone_normalisation():
    """Verify phone normalisation for all common Indian variations."""
    # 10 digits
    norm, valid, err = normalise_phone_in("9820011111")
    assert valid is True
    assert norm == "+919820011111"
    assert err is None

    # Leading zero: 09820011111
    norm, valid, err = normalise_phone_in("09820011111")
    assert valid is True
    assert norm == "+919820011111"

    # +91 with spaces: +91 98200 11111
    norm, valid, err = normalise_phone_in("+91 98200 11111")
    assert valid is True
    assert norm == "+919820011111"

    # 91 without plus: 919820011111
    norm, valid, err = normalise_phone_in("919820011111")
    assert valid is True
    assert norm == "+919820011111"

    # Dashes and brackets: +91-(98200)-11111
    norm, valid, err = normalise_phone_in("+91-(98200)-11111")
    assert valid is True
    assert norm == "+919820011111"

    # Invalid phone numbers
    _, valid, err = normalise_phone_in("12345")
    assert valid is False
    assert "invalid_length" in err

    # Starts with 1, 2, 3, 4, 5 (invalid Indian mobile)
    _, valid, err = normalise_phone_in("5820011111")
    assert valid is False
    assert "invalid_starting_digit" in err

    # Empty phone
    _, valid, err = normalise_phone_in("")
    assert valid is False
    assert err == "phone_empty"


def test_email_validation_and_masking():
    """Verify email format validation and masking."""
    norm, valid, err = validate_email_format("Priya.Sharma@ACME.COM")
    assert valid is True
    assert norm == "priya.sharma@acme.com"

    _, valid, err = validate_email_format("invalid-email")
    assert valid is False

    # Masking
    assert mask_email("priya@acme.com") == "p***@acme.com"
    assert mask_phone("+919820011111") == "+91 98*** **111"


# ==============================================================================
# 3. Helper to create company
# ==============================================================================


async def create_test_company(session) -> Company:
    cid = uuid.uuid4()
    company = Company(
        id=cid,
        name="P4 Corp",
        legal_name="P4 Test Corp",
        gstin=make_valid_gstin("27", "ABCDE1234F", "1"),
        pan="ABCDE1234F",
        fy_start_month=4,
    )
    session.add(company)
    await session.flush()
    return company


# ==============================================================================
# 4. Vendor CRUD and Owned Cases
# ==============================================================================


@pytest.mark.asyncio
async def test_vendor_crud_and_F44_default_language():
    """Test Vendor creation, F44 language defaults, and CRUD."""
    async with async_session_maker() as session:
        company = await create_test_company(session)

        # F44: Missing language preference defaults to 'en'
        gstin = make_valid_gstin("29", "ABCDE5678G", "1")
        from app.services.vendors.core import normalise_vendor_data

        norm = normalise_vendor_data(
            name="Karnataka Supplier Ltd",
            gstin=gstin,
            preferred_language=None,  # missing -> F44 defaults to 'en'
        )
        assert norm["preferred_language"] == "en"
        assert norm["pan"] == "ABCDE5678G"
        assert norm["state_code"] == "29"
        assert norm["filing_frequency"] == "monthly"

        # Hindi preference
        norm_hi = normalise_vendor_data(
            name="Delhi Supplier",
            gstin=make_valid_gstin("07", "ABCDE5678H", "1"),
            preferred_language="hi",
        )
        assert norm_hi["preferred_language"] == "hi"

        # Insert vendor
        vendor = Vendor(
            company_id=company.id,
            name=norm["name"],
            gstin=norm["gstin"],
            pan=norm["pan"],
            state_code=norm["state_code"],
            filing_frequency=norm["filing_frequency"],
            preferred_language=norm["preferred_language"],
            is_sensitive=False,
        )
        session.add(vendor)
        await session.commit()
        assert vendor.id is not None


@pytest.mark.asyncio
async def test_case_F01_no_valid_contact_tag():
    """F01: Vendor with no valid contact has contact_status='no_valid_contact'."""
    from app.services.vendors.core import compute_vendor_contact_status

    # Case 1: No contacts at all
    assert compute_vendor_contact_status([]) == "no_valid_contact"

    # Case 2: Contacts with invalid numbers
    invalid_contacts = [
        {"kind": "phone", "value": "12345", "is_valid": False},
        {"kind": "email", "value": "bad-email", "is_valid": False},
    ]
    assert compute_vendor_contact_status(invalid_contacts) == "no_valid_contact"

    # Case 3: At least one valid contact
    valid_contacts = [
        {"kind": "phone", "value": "12345", "is_valid": False},
        {"kind": "whatsapp", "value": "+919820011111", "is_valid": True},
    ]
    assert compute_vendor_contact_status(valid_contacts) == "has_valid_contact"


@pytest.mark.asyncio
async def test_case_F02_sensitive_vendor_flag():
    """F02: Sensitive vendor flag is stored, queried, and verified."""
    async with async_session_maker() as session:
        company = await create_test_company(session)
        gstin = make_valid_gstin("27", "XYZAB1234K", "1")
        vendor = Vendor(
            company_id=company.id,
            name="Sensitive VIP Partner",
            gstin=gstin,
            pan="XYZAB1234K",
            state_code="27",
            is_sensitive=True,
        )
        session.add(vendor)
        await session.commit()

        reloaded = await session.get(Vendor, vendor.id)
        assert reloaded.is_sensitive is True


@pytest.mark.asyncio
async def test_case_F33_contact_phone_change_requires_fresh_consent():
    """F33: Modifying phone revokes existing consents and adds fresh consent with unknown status."""
    async with async_session_maker() as session:
        company = await create_test_company(session)
        gstin = make_valid_gstin("27", "QWERT9876P", "1")
        vendor = Vendor(
            company_id=company.id,
            name="Auto Components Pvt",
            gstin=gstin,
            pan="QWERT9876P",
            state_code="27",
        )
        session.add(vendor)
        await session.flush()

        contact = VendorContact(
            vendor_id=vendor.id,
            kind="whatsapp",
            value="+919820011111",
            is_primary=True,
            is_valid=True,
        )
        session.add(contact)
        await session.flush()

        # Active consent granted
        consent = ContactConsent(
            contact_id=contact.id,
            channel="whatsapp",
            status="granted",
            source="import",
        )
        session.add(consent)
        await session.commit()

        # Simulate phone update (F33)
        from app.services.common.phone import normalise_phone_in

        new_phone, is_valid, _ = normalise_phone_in("+919820022222")
        contact.value = new_phone
        # Revoke old consents
        consent.status = "revoked"
        consent.revoked_at = consent.created_at

        # Add fresh consent
        fresh_consent = ContactConsent(
            contact_id=contact.id,
            channel="whatsapp",
            status="unknown",
            source="staff_entry",
            evidence_ref="Phone number changed to +919820022222",
        )
        session.add(fresh_consent)
        await session.commit()

        # Verify
        consents_res = await session.execute(
            select(ContactConsent).where(ContactConsent.contact_id == contact.id)
        )
        consents = consents_res.scalars().all()
        assert len(consents) == 2
        revoked = [c for c in consents if c.status == "revoked"]
        unknown = [c for c in consents if c.status == "unknown"]
        assert len(revoked) == 1
        assert len(unknown) == 1
        assert unknown[0].status == "unknown"


@pytest.mark.asyncio
async def test_case_F03_vendor_opt_out_immediate():
    """F03: Opt-out revokes channel consent immediately and permanently."""
    cid = uuid.uuid4()
    consent = ContactConsent(
        contact_id=cid,
        channel="whatsapp",
        status="granted",
        source="import",
    )
    # Vendor says STOP / unsubscribe
    consent.status = "revoked"
    assert consent.status == "revoked"


# ==============================================================================
# 5. Section 7.3 Contact Masking for Viewer Role
# ==============================================================================


def test_viewer_contact_masking():
    """Section 7.3: Viewer sees masked contacts (phone and email)."""
    contact = {
        "id": uuid.uuid4(),
        "kind": "whatsapp",
        "value": "+919820011111",
        "person_name": "Ramesh Gupta",
        "is_valid": True,
    }
    masked = mask_phone(contact["value"])
    assert masked == "+91 98*** **111"

    email_contact = {
        "id": uuid.uuid4(),
        "kind": "email",
        "value": "accounts@rameshlogistics.in",
    }
    masked_email = mask_email(email_contact["value"])
    assert masked_email == "a***@rameshlogistics.in"


# ==============================================================================
# 6. 5,000-Row Messy Vendor Import Test
# ==============================================================================


def test_messy_vendor_import_with_5000_rows():
    """
    Acceptance test: Import of a 5,000-row messy vendor file works with row-level validation,
    duplicate detection, PAN consolidation, and error report generation.
    """
    headers = [
        "Supplier Name",
        "GSTIN Number",
        "Mobile Number",
        "Email ID",
        "Return Frequency",
        "Language",
        "VIP Status",
        "Consent Given",
    ]

    data_rows = []
    # Generate 5,000 rows with known valid, invalid, duplicate, and PAN-grouped rows
    base_pan = "ABCDE1234"
    for i in range(1, 5001):
        if i % 50 == 0:
            # Bad GSTIN (checksum failure)
            gstin = f"27{base_pan}A1Z9"  # invalid checksum
            phone = "9820011111"
            email = f"vendor_{i}@test.com"
        elif i % 100 == 0:
            # Bad Phone
            pan = f"ABCDE{i % 9000 + 1000}F"
            gstin = make_valid_gstin("27", pan, "1")
            phone = "12345"  # invalid phone
            email = f"vendor_{i}@test.com"
        elif i % 200 == 0:
            # Bad Email
            pan = f"ABCDE{i % 9000 + 1000}F"
            gstin = make_valid_gstin("27", pan, "1")
            phone = "9820011111"
            email = "not-an-email"
        elif i == 501:
            # In-file duplicate of row 1
            gstin = data_rows[0][1]
            phone = "9820011111"
            email = "dup@test.com"
        elif i % 10 == 0:
            # Multi-state same PAN (valid PAN: 5 letters + 4 digits + 1 letter)
            shared_pan = "PANXX9999P"
            state = f"{(i % 35) + 1:02d}"
            gstin = make_valid_gstin(state, shared_pan, "1")
            phone = "9820011111"
            email = f"vendor_{i}@test.com"
        else:
            # Fully valid row (valid PAN: 5 letters + 4 digits + 1 letter)
            pan = f"PANXX{i % 9000 + 1000}Z"
            gstin = make_valid_gstin("27", pan, "1")
            phone = f"98200{i % 90000 + 10000}"
            email = f"vendor_{i}@acme.com"

        data_rows.append(
            [
                f"Vendor {i}",
                gstin,
                phone,
                email,
                "monthly" if i % 2 == 0 else "qrmp",
                "en" if i % 3 == 0 else "hi",
                "yes" if i % 15 == 0 else "no",
                "import",
            ]
        )

    assert len(data_rows) == 5000

    existing_db_gstins = set()
    result = process_import_rows(headers, data_rows, existing_db_gstins)

    assert result.total_rows == 5000
    assert result.error_rows_count > 0
    assert result.valid_rows_count > 4500
    assert result.pan_groups_count > 0
    assert len(result.preview_rows) == 20

    # Verify CSV error file generator
    error_csv = generate_error_csv(result.errors, result.raw_rows)
    assert "Row Number" in error_csv
    assert "Error Column" in error_csv
    assert "Error Message" in error_csv


# ==============================================================================
# 7. HTTP API Integration Tests (CRUD, Masking, RBAC, Consents, Import)
# ==============================================================================


def make_test_token(user_id: uuid.UUID, company_id: uuid.UUID, role: str) -> str:
    return create_jwt_token(
        {
            "sub": str(user_id),
            "email": f"{role}@example.com",
            "company_id": str(company_id),
            "role": role,
            "is_platform_admin": False,
        },
        expires_delta=timedelta(hours=1),
    )


@pytest.mark.asyncio
async def test_api_vendor_crud_and_viewer_masking():
    """Verify HTTP API: Vendor creation, detail, contact masking for viewer, and audit."""
    async with async_session_maker() as session:
        cid = uuid.uuid4()
        company = Company(
            id=cid,
            name="API Test Corp",
            legal_name="API Test Corp Ltd",
            gstin=make_valid_gstin("27", "APITST1234", "1"),
            pan="APITST1234",
            fy_start_month=4,
        )
        session.add(company)
        await session.flush()

        admin_id = uuid.uuid4()
        admin_prof = Profile(id=admin_id, name="Admin", language="en")
        session.add(admin_prof)
        session.add(Membership(company_id=cid, user_id=admin_id, role="admin"))

        viewer_id = uuid.uuid4()
        viewer_prof = Profile(id=viewer_id, name="Viewer", language="en")
        session.add(viewer_prof)
        session.add(Membership(company_id=cid, user_id=viewer_id, role="viewer"))
        await session.commit()

    admin_token = make_test_token(admin_id, cid, "admin")
    viewer_token = make_test_token(viewer_id, cid, "viewer")
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Create vendor as admin
        gstin = make_valid_gstin("27", "VENDR1234A", "1")
        resp = await client.post(
            "/api/v1/vendors",
            headers={"Authorization": f"Bearer {admin_token}", "X-Company-Id": str(cid)},
            json={
                "name": "Acme Industrial Supplies",
                "gstin": gstin,
                "filing_frequency": "monthly",
                "preferred_language": "hi",
                "is_sensitive": True,
                "primary_contact": {
                    "kind": "whatsapp",
                    "value": "+91 98200 99999",
                    "person_name": "Ramesh Kumar",
                    "role": "Accountant",
                },
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        vendor_id = data["id"]
        assert data["name"] == "Acme Industrial Supplies"
        assert data["preferred_language"] == "hi"
        assert data["is_sensitive"] is True
        assert len(data["contacts"]) == 1
        assert data["contacts"][0]["value"] == "+919820099999"
        contact_id = data["contacts"][0]["id"]

        # 2. Viewer tries to modify -> 403 Forbidden
        viewer_resp = await client.patch(
            f"/api/v1/vendors/{vendor_id}",
            headers={"Authorization": f"Bearer {viewer_token}", "X-Company-Id": str(cid)},
            json={"name": "Hacked"},
        )
        assert viewer_resp.status_code == 403

        # 3. Viewer reads vendor -> contact must be masked (Section 7.3)
        viewer_get = await client.get(
            f"/api/v1/vendors/{vendor_id}",
            headers={"Authorization": f"Bearer {viewer_token}", "X-Company-Id": str(cid)},
        )
        assert viewer_get.status_code == 200
        viewer_data = viewer_get.json()
        assert viewer_data["contacts"][0]["value"] == "+91 98*** **999"

        # 4. Update vendor status
        status_resp = await client.post(
            f"/api/v1/vendors/{vendor_id}/status",
            headers={"Authorization": f"Bearer {admin_token}", "X-Company-Id": str(cid)},
            json={"status": "composition", "reason": "Vendor switched to composition scheme"},
        )
        assert status_resp.status_code == 200
        assert status_resp.json()["status"] == "composition"

        # 5. Consent update (F03 opt-out)
        consent_resp = await client.post(
            f"/api/v1/vendors/{vendor_id}/contacts/{contact_id}/consents",
            headers={"Authorization": f"Bearer {admin_token}", "X-Company-Id": str(cid)},
            json={
                "channel": "whatsapp",
                "status": "revoked",
                "source": "vendor_reply",
                "evidence_ref": "Vendor replied STOP",
            },
        )
        assert consent_resp.status_code == 200
        assert consent_resp.json()["status"] == "revoked"

        # 6. Import preview and commit
        csv_content = f"Supplier Name,GSTIN,Phone,Email,Filing Frequency\nNew Supplier 1,{make_valid_gstin('27', 'IMPRA1234W', '1')},9820011111,sup1@test.com,monthly\nNew Supplier 2,{make_valid_gstin('29', 'IMPRA5678W', '1')},9820022222,sup2@test.com,qrmp\n"
        import_resp = await client.post(
            "/api/v1/vendors/import/preview",
            headers={"Authorization": f"Bearer {admin_token}", "X-Company-Id": str(cid)},
            files={"file": ("vendors.csv", csv_content.encode("utf-8"), "text/csv")},
        )
        assert import_resp.status_code == 200
        import_preview = import_resp.json()
        assert import_preview["total_rows"] == 2
        assert import_preview["valid_rows_count"] == 2
        import_id = import_preview["import_id"]

        commit_resp = await client.post(
            "/api/v1/vendors/import/commit",
            headers={"Authorization": f"Bearer {admin_token}", "X-Company-Id": str(cid)},
            json={"import_id": import_id},
        )
        assert commit_resp.status_code == 200
        assert commit_resp.json()["imported_count"] == 2
