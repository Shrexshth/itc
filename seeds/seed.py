"""
Seed Script for 7teen ITC Follow-up Portal.
Populates dev/test fixtures per Phase P2 prompt:
- 2 Plans (growth, enterprise)
- 2 Companies (Acme Industrial Supplies, Bharat Logistics)
- 4 Users per company (one per role: admin, accounts, purchase, viewer)
- 40 Vendors with checksum-valid GSTINs, PANs, contacts and consents.
"""

import asyncio
from datetime import datetime, timezone
from pathlib import Path
import sys
import uuid

# Ensure apps/api is in Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "apps" / "api"))

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.gstin import make_valid_gstin
from app.core.settings_schema import CompanySettings
from app.db.models import (
    Company,
    ContactConsent,
    Membership,
    Plan,
    Profile,
    Vendor,
    VendorContact,
)
from app.db.session import async_session_maker, engine

COMPANY_A_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
COMPANY_B_ID = uuid.UUID("22222222-2222-2222-2222-222222222222")

# Fixed profiles for predictable testing
USER_SEEDS = [
    # Company A
    {
        "id": uuid.UUID("a1111111-0000-0000-0000-000000000001"),
        "company_id": COMPANY_A_ID,
        "name": "Aarav Sharma",
        "email": "admin_a@acme.com",
        "role": "admin",
        "phone": "+919820011111",
    },
    {
        "id": uuid.UUID("a1111111-0000-0000-0000-000000000002"),
        "company_id": COMPANY_A_ID,
        "name": "Priya Nair",
        "email": "accounts_a@acme.com",
        "role": "accounts",
        "phone": "+919820011112",
    },
    {
        "id": uuid.UUID("a1111111-0000-0000-0000-000000000003"),
        "company_id": COMPANY_A_ID,
        "name": "Vikram Malhotra",
        "email": "purchase_a@acme.com",
        "role": "purchase",
        "phone": "+919820011113",
    },
    {
        "id": uuid.UUID("a1111111-0000-0000-0000-000000000004"),
        "company_id": COMPANY_A_ID,
        "name": "Neha Joshi",
        "email": "viewer_a@acme.com",
        "role": "viewer",
        "phone": "+919820011114",
    },
    # Company B
    {
        "id": uuid.UUID("b2222222-0000-0000-0000-000000000001"),
        "company_id": COMPANY_B_ID,
        "name": "Rohan Deshmukh",
        "email": "admin_b@bharat.com",
        "role": "admin",
        "phone": "+919830022221",
    },
    {
        "id": uuid.UUID("b2222222-0000-0000-0000-000000000002"),
        "company_id": COMPANY_B_ID,
        "name": "Ananya Roy",
        "email": "accounts_b@bharat.com",
        "role": "accounts",
        "phone": "+919830022222",
    },
    {
        "id": uuid.UUID("b2222222-0000-0000-0000-000000000003"),
        "company_id": COMPANY_B_ID,
        "name": "Suresh Patel",
        "email": "purchase_b@bharat.com",
        "role": "purchase",
        "phone": "+919830022223",
    },
    {
        "id": uuid.UUID("b2222222-0000-0000-0000-000000000004"),
        "company_id": COMPANY_B_ID,
        "name": "Meera Iyer",
        "email": "viewer_b@bharat.com",
        "role": "viewer",
        "phone": "+919830022224",
    },
]

STATES = ["27", "29", "07", "24", "33", "06", "19", "09"]
LANGUAGES = ["en", "hi", "mr"]
FREQUENCIES = ["monthly", "qrmp"]


async def run_seed() -> None:
    print(f"Connecting to database: {settings.DATABASE_URL}")
    async with async_session_maker() as session:
        # Disable RLS temporarily during seed execution by superuser session
        await session.execute(text("SET LOCAL row_security = off;"))

        # 1. Seed Plans
        print("Seeding Plans...")
        plans_data = [
            {
                "code": "growth",
                "name": "Growth Plan",
                "limits": {
                    "vendors": 500,
                    "uploads_per_month": 50,
                    "whatsapp_msgs": 2000,
                    "voice_minutes": 200,
                    "seats": 5,
                },
                "price_info": {"monthly_inr": 4999},
            },
            {
                "code": "enterprise",
                "name": "Enterprise Plan",
                "limits": {
                    "vendors": 5000,
                    "uploads_per_month": 500,
                    "whatsapp_msgs": 20000,
                    "voice_minutes": 2000,
                    "seats": 25,
                },
                "price_info": {"monthly_inr": 19999},
            },
        ]
        created_plans = {}
        for p in plans_data:
            existing = (
                await session.execute(select(Plan).where(Plan.code == p["code"]))
            ).scalar_one_or_none()
            if not existing:
                plan_inst = Plan(**p)
                session.add(plan_inst)
                await session.flush()
                created_plans[p["code"]] = plan_inst
            else:
                created_plans[p["code"]] = existing

        # 2. Seed Companies
        print("Seeding Companies...")
        default_settings = CompanySettings().model_dump(mode="json")
        companies_data = [
            {
                "id": COMPANY_A_ID,
                "name": "Acme Industrial Supplies",
                "legal_name": "Acme Industrial Supplies Private Limited",
                "gstin": make_valid_gstin("27", "AABCA1234Z", "1"),
                "pan": "AABCA1234Z",
                "fy_start_month": 4,
                "timezone": "Asia/Kolkata",
                "plan_id": created_plans["growth"].id,
                "status": "active",
                "settings": default_settings,
                "feature_flags": {"enable_voice": True, "enable_whatsapp": True},
            },
            {
                "id": COMPANY_B_ID,
                "name": "Bharat Logistics & Warehousing",
                "legal_name": "Bharat Logistics and Warehousing Limited",
                "gstin": make_valid_gstin("29", "BBBCB5678Y", "1"),
                "pan": "BBBCB5678Y",
                "fy_start_month": 4,
                "timezone": "Asia/Kolkata",
                "plan_id": created_plans["enterprise"].id,
                "status": "active",
                "settings": default_settings,
                "feature_flags": {"enable_voice": True, "enable_whatsapp": True},
            },
        ]
        for c in companies_data:
            existing = (
                await session.execute(select(Company).where(Company.id == c["id"]))
            ).scalar_one_or_none()
            if not existing:
                session.add(Company(**c))

        await session.flush()

        # 3. Seed Users & Memberships
        print("Seeding Users & Memberships...")
        for u in USER_SEEDS:
            prof = (
                await session.execute(select(Profile).where(Profile.id == u["id"]))
            ).scalar_one_or_none()
            if not prof:
                prof = Profile(
                    id=u["id"],
                    name=u["name"],
                    phone=u["phone"],
                    language="en",
                )
                session.add(prof)
                await session.flush()

            mem = (
                await session.execute(
                    select(Membership).where(
                        Membership.company_id == u["company_id"],
                        Membership.user_id == u["id"],
                    )
                )
            ).scalar_one_or_none()
            if not mem:
                session.add(
                    Membership(
                        company_id=u["company_id"],
                        user_id=u["id"],
                        role=u["role"],
                        status="active",
                    )
                )

        await session.flush()

        # 4. Seed 40 Vendors with Valid GSTINs (20 per company)
        print("Seeding 40 Vendors with Valid GSTINs and Contacts...")
        vendor_names = [
            "Apex Steel Dynamics", "Bluecrest Tech Solutions", "Crystal Clean Packaging",
            "Delta Wire Industries", "Evergreen Agro Supplies", "Fortuna Logistics Corp",
            "Gateway Fasteners Ltd", "Horizon Polymers Inc", "Imperial Bearing Works",
            "Jupiter Electricals", "Kalyan Tube Fittings", "Luminary Paints Ltd",
            "Marathon Rubber Mills", "Navkar Valve Systems", "Orbit Chemical Solutions",
            "Paramount Pipes India", "Quantum Metal Works", "Reliance Auto Spares",
            "Supreme Textile Mills", "Trident Safety Gear",
        ]

        now_utc = datetime.now(timezone.utc)
        for comp_idx, comp_id in enumerate([COMPANY_A_ID, COMPANY_B_ID]):
            prefix = "A" if comp_idx == 0 else "B"
            for v_idx, name in enumerate(vendor_names):
                full_name = f"{name} ({prefix})"
                state = STATES[v_idx % len(STATES)]
                # Deterministic 10-char PAN
                pan_letters = f"AA{prefix}{chr(65 + (v_idx % 26))}A"
                pan_digits = f"{1000 + v_idx:04d}"
                pan = f"{pan_letters}{pan_digits}Z"
                gstin = make_valid_gstin(state, pan, "1")

                existing_v = (
                    await session.execute(
                        select(Vendor).where(
                            Vendor.company_id == comp_id,
                            Vendor.gstin == gstin,
                        )
                    )
                ).scalar_one_or_none()

                if not existing_v:
                    vendor_inst = Vendor(
                        company_id=comp_id,
                        name=full_name,
                        gstin=gstin,
                        pan=pan,
                        state_code=state,
                        status="active",
                        filing_frequency=FREQUENCIES[v_idx % len(FREQUENCIES)],
                        preferred_language=LANGUAGES[v_idx % len(LANGUAGES)],
                        is_sensitive=(v_idx == 0),
                        notes=f"Key supplier #{v_idx + 1} for tenant {prefix}",
                    )
                    session.add(vendor_inst)
                    await session.flush()

                    # Add WhatsApp Contact
                    wa_phone = f"+9198{comp_idx}{v_idx:02d}12345"
                    c1 = VendorContact(
                        vendor_id=vendor_inst.id,
                        kind="whatsapp",
                        value=wa_phone,
                        person_name=f"Accounts Manager {v_idx + 1}",
                        role="Accounts Head",
                        is_primary=True,
                        is_valid=True,
                        last_verified_at=now_utc,
                    )
                    session.add(c1)
                    await session.flush()

                    session.add(
                        ContactConsent(
                            contact_id=c1.id,
                            channel="whatsapp",
                            status="granted",
                            source="import",
                            granted_at=now_utc,
                            evidence_ref=f"Initial vendor onboarding form #{v_idx + 1}",
                        )
                    )

                    # Add Email Contact
                    email_val = f"billing.{prefix.lower()}{v_idx + 1}@{name.lower().replace(' ', '')[:8]}.in"
                    c2 = VendorContact(
                        vendor_id=vendor_inst.id,
                        kind="email",
                        value=email_val,
                        person_name=f"Finance Team {v_idx + 1}",
                        role="Billing In-Charge",
                        is_primary=False,
                        is_valid=True,
                        last_verified_at=now_utc,
                    )
                    session.add(c2)
                    await session.flush()

                    session.add(
                        ContactConsent(
                            contact_id=c2.id,
                            channel="email",
                            status="granted",
                            source="vendor_reply",
                            granted_at=now_utc,
                            evidence_ref=f"Vendor reply email agreement #{v_idx + 1}",
                        )
                    )

        await session.commit()
        print("Database seeded successfully with 2 companies, 8 users, 40 vendors, contacts, and consents!")


if __name__ == "__main__":
    asyncio.run(run_seed())
