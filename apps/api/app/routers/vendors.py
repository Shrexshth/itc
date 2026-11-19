"""
Vendors, Contacts, Consents, and Imports router.
"""

import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Query, Response, UploadFile, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import utc_now
from app.core.deps import get_db, require_permission_dep
from app.core.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.core.tenancy import TenantContext
from app.db.models import Case, ContactConsent, Vendor, VendorContact
from app.schemas.vendors import (
    ConsentUpdateIn,
    ContactConsentOut,
    ImportRowErrorOut,
    VendorContactCreate,
    VendorContactOut,
    VendorContactUpdate,
    VendorCreate,
    VendorDetailOut,
    VendorImportCommitIn,
    VendorImportCommitOut,
    VendorImportPreviewOut,
    VendorOut,
    VendorStatusUpdate,
    VendorUpdate,
)
from app.services.audit import record_audit_log
from app.services.vendors.core import (
    compute_vendor_contact_status,
    mask_contact_for_viewer,
    normalise_vendor_data,
    validate_contact_value,
)
from app.services.vendors.importer import (
    ImportPreviewResult,
    generate_error_csv,
    parse_csv_stream,
    parse_excel_stream,
    process_import_rows,
)

router = APIRouter(prefix="/vendors", tags=["vendors"])

# Temporary in-memory cache for import preview sessions
_IMPORT_SESSIONS: Dict[str, Dict[str, Any]] = {}


@router.get("", response_model=List[VendorOut])
async def list_vendors(
    q: Optional[str] = Query(None, description="Search by name, GSTIN, or PAN"),
    status: Optional[str] = Query(None, description="Filter by status"),
    filing_frequency: Optional[str] = Query(None, description="Filter by filing frequency"),
    is_sensitive: Optional[bool] = Query(None, description="Filter by sensitive flag"),
    pan: Optional[str] = Query(None, description="Filter by PAN group"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> List[VendorOut]:
    """List vendors for the current company."""
    query = (
        select(Vendor)
        .where(Vendor.company_id == tenant_ctx.company_id)
        .options(selectinload(Vendor.contacts))
    )

    if q:
        search = f"%{q.strip().upper()}%"
        query = query.where(
            or_(
                func.upper(Vendor.name).like(search),
                Vendor.gstin.like(search),
                Vendor.pan.like(search),
            )
        )
    if status:
        query = query.where(Vendor.status == status)
    if filing_frequency:
        query = query.where(Vendor.filing_frequency == filing_frequency)
    if is_sensitive is not None:
        query = query.where(Vendor.is_sensitive == is_sensitive)
    if pan:
        query = query.where(Vendor.pan == pan.strip().upper())

    query = query.order_by(Vendor.name.asc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    vendors = result.scalars().all()

    # Get open cases count per vendor
    vendor_ids = [v.id for v in vendors]
    cases_map: Dict[uuid.UUID, int] = {}
    if vendor_ids:
        case_counts = await db.execute(
            select(Case.vendor_id, func.count(Case.id))
            .where(
                Case.company_id == tenant_ctx.company_id,
                Case.vendor_id.in_(vendor_ids),
                Case.status.not_in(["resolved", "closed"]),
            )
            .group_by(Case.vendor_id)
        )
        cases_map = dict(case_counts.all())

    output = []
    for v in vendors:
        contact_dicts = [
            {"is_valid": c.is_valid, "kind": c.kind, "value": c.value} for c in v.contacts
        ]
        contact_status = compute_vendor_contact_status(contact_dicts)
        output.append(
            VendorOut(
                id=v.id,
                company_id=v.company_id,
                name=v.name,
                gstin=v.gstin,
                pan=v.pan,
                state_code=v.state_code,
                status=v.status,
                filing_frequency=v.filing_frequency,
                preferred_language=v.preferred_language,
                is_sensitive=v.is_sensitive,
                owner_user_id=v.owner_user_id,
                contact_status=contact_status,
                contacts_count=len(v.contacts),
                open_cases_count=cases_map.get(v.id, 0),
                created_at=v.created_at,
                updated_at=v.updated_at,
            )
        )

    return output


@router.post("", response_model=VendorDetailOut, status_code=status.HTTP_201_CREATED)
async def create_vendor(
    payload: VendorCreate,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> VendorDetailOut:
    """Create a new vendor in the active company."""
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot create vendors")

    # Check for duplicate GSTIN in same company
    clean_gstin = payload.gstin.strip().upper()
    existing = await db.execute(
        select(Vendor).where(
            Vendor.company_id == tenant_ctx.company_id,
            Vendor.gstin == clean_gstin,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictError(f"Vendor with GSTIN {clean_gstin} already exists")

    try:
        norm = normalise_vendor_data(
            name=payload.name,
            gstin=payload.gstin,
            filing_frequency=payload.filing_frequency,
            preferred_language=payload.preferred_language,
            is_sensitive=payload.is_sensitive,
            owner_user_id=payload.owner_user_id,
            notes=payload.notes,
        )
    except ValueError as e:
        raise ValidationError(str(e)) from e

    vendor = Vendor(
        company_id=tenant_ctx.company_id,
        name=norm["name"],
        gstin=norm["gstin"],
        pan=norm["pan"],
        state_code=norm["state_code"],
        filing_frequency=norm["filing_frequency"],
        preferred_language=norm["preferred_language"],
        is_sensitive=norm["is_sensitive"],
        owner_user_id=norm["owner_user_id"],
        notes=norm["notes"],
        status="active",
    )
    db.add(vendor)
    await db.flush()

    # Optional primary contact
    contacts_out = []
    if payload.primary_contact:
        c_in = payload.primary_contact
        norm_val, is_valid, invalid_reason = validate_contact_value(c_in.kind, c_in.value)
        contact = VendorContact(
            vendor_id=vendor.id,
            kind=c_in.kind,
            value=norm_val,
            person_name=c_in.person_name,
            role=c_in.role,
            is_primary=True,
            is_valid=is_valid,
            invalid_reason=invalid_reason,
            last_verified_at=utc_now() if is_valid else None,
        )
        db.add(contact)
        await db.flush()

        # Create initial consent
        consent = ContactConsent(
            contact_id=contact.id,
            channel=contact.kind,
            status="granted" if is_valid else "unknown",
            source=c_in.consent_source or "staff_entry",
            granted_at=utc_now() if is_valid else None,
        )
        db.add(consent)
        await db.flush()

        contacts_out.append(
            VendorContactOut(
                id=contact.id,
                vendor_id=contact.vendor_id,
                kind=contact.kind,
                value=contact.value,
                person_name=contact.person_name,
                role=contact.role,
                is_primary=contact.is_primary,
                is_valid=contact.is_valid,
                invalid_reason=contact.invalid_reason,
                last_verified_at=contact.last_verified_at,
                consents=[
                    ContactConsentOut(
                        id=consent.id,
                        channel=consent.channel,
                        status=consent.status,
                        source=consent.source,
                        granted_at=consent.granted_at,
                        revoked_at=consent.revoked_at,
                        evidence_ref=consent.evidence_ref,
                        created_at=consent.created_at,
                    )
                ],
                created_at=contact.created_at,
                updated_at=contact.updated_at,
            )
        )

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="create",
        entity_type="vendor",
        entity_id=vendor.id,
        after={
            "name": vendor.name,
            "gstin": vendor.gstin,
            "pan": vendor.pan,
            "is_sensitive": vendor.is_sensitive,
            "preferred_language": vendor.preferred_language,
        },
    )
    await db.commit()

    contact_status = compute_vendor_contact_status([c.model_dump() for c in contacts_out])

    return VendorDetailOut(
        id=vendor.id,
        company_id=vendor.company_id,
        name=vendor.name,
        gstin=vendor.gstin,
        pan=vendor.pan,
        state_code=vendor.state_code,
        status=vendor.status,
        filing_frequency=vendor.filing_frequency,
        preferred_language=vendor.preferred_language,
        is_sensitive=vendor.is_sensitive,
        owner_user_id=vendor.owner_user_id,
        notes=vendor.notes,
        contact_status=contact_status,
        contacts=contacts_out,
        created_at=vendor.created_at,
        updated_at=vendor.updated_at,
    )


@router.get("/{vendor_id}", response_model=VendorDetailOut)
async def get_vendor(
    vendor_id: uuid.UUID,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> VendorDetailOut:
    """Get single vendor with full details and contacts."""
    res = await db.execute(
        select(Vendor)
        .where(
            Vendor.id == vendor_id,
            Vendor.company_id == tenant_ctx.company_id,
        )
        .options(
            selectinload(Vendor.contacts).selectinload(VendorContact.consents),
        )
    )
    vendor = res.scalar_one_or_none()
    if not vendor:
        raise NotFoundError("Vendor not found")

    contacts_out = []
    for c in vendor.contacts:
        c_dict = {
            "id": c.id,
            "vendor_id": c.vendor_id,
            "kind": c.kind,
            "value": c.value,
            "person_name": c.person_name,
            "role": c.role,
            "is_primary": c.is_primary,
            "is_valid": c.is_valid,
            "invalid_reason": c.invalid_reason,
            "last_verified_at": c.last_verified_at,
            "consents": [
                ContactConsentOut(
                    id=cs.id,
                    channel=cs.channel,
                    status=cs.status,
                    source=cs.source,
                    granted_at=cs.granted_at,
                    revoked_at=cs.revoked_at,
                    evidence_ref=cs.evidence_ref,
                    created_at=cs.created_at,
                )
                for cs in c.consents
            ],
            "created_at": c.created_at,
            "updated_at": c.updated_at,
        }
        # Mask contacts for viewer role per Section 7.3
        if tenant_ctx.role == "viewer":
            c_dict = mask_contact_for_viewer(c_dict)

        contacts_out.append(VendorContactOut.model_validate(c_dict))

    contact_status = compute_vendor_contact_status([c.model_dump() for c in contacts_out])

    return VendorDetailOut(
        id=vendor.id,
        company_id=vendor.company_id,
        name=vendor.name,
        gstin=vendor.gstin,
        pan=vendor.pan,
        state_code=vendor.state_code,
        status=vendor.status,
        filing_frequency=vendor.filing_frequency,
        preferred_language=vendor.preferred_language,
        is_sensitive=vendor.is_sensitive,
        owner_user_id=vendor.owner_user_id,
        notes=vendor.notes,
        contact_status=contact_status,
        contacts=contacts_out,
        created_at=vendor.created_at,
        updated_at=vendor.updated_at,
    )


@router.patch("/{vendor_id}", response_model=VendorDetailOut)
async def update_vendor(
    vendor_id: uuid.UUID,
    payload: VendorUpdate,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> VendorDetailOut:
    """Update vendor attributes."""
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot modify vendors")

    res = await db.execute(
        select(Vendor).where(
            Vendor.id == vendor_id,
            Vendor.company_id == tenant_ctx.company_id,
        )
    )
    vendor = res.scalar_one_or_none()
    if not vendor:
        raise NotFoundError("Vendor not found")

    old_state = {
        "name": vendor.name,
        "filing_frequency": vendor.filing_frequency,
        "preferred_language": vendor.preferred_language,
        "is_sensitive": vendor.is_sensitive,
        "owner_user_id": str(vendor.owner_user_id) if vendor.owner_user_id else None,
        "notes": vendor.notes,
    }

    if payload.name is not None:
        vendor.name = payload.name.strip()
    if payload.filing_frequency is not None:
        freq = payload.filing_frequency.lower().strip()
        if freq in ("monthly", "qrmp"):
            vendor.filing_frequency = freq
    if payload.preferred_language is not None:
        lang = payload.preferred_language.lower().strip()
        vendor.preferred_language = lang if lang in ("en", "hi", "mr") else "en"
    if payload.is_sensitive is not None:
        vendor.is_sensitive = payload.is_sensitive
    if payload.owner_user_id is not None:
        vendor.owner_user_id = payload.owner_user_id
    if payload.notes is not None:
        vendor.notes = payload.notes.strip()

    vendor.updated_at = utc_now()

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="update",
        entity_type="vendor",
        entity_id=vendor.id,
        before=old_state,
        after={
            "name": vendor.name,
            "filing_frequency": vendor.filing_frequency,
            "preferred_language": vendor.preferred_language,
            "is_sensitive": vendor.is_sensitive,
            "owner_user_id": str(vendor.owner_user_id) if vendor.owner_user_id else None,
            "notes": vendor.notes,
        },
    )
    await db.commit()
    return await get_vendor(vendor_id, tenant_ctx, db)


@router.post("/{vendor_id}/status", response_model=VendorDetailOut)
async def update_vendor_status(
    vendor_id: uuid.UUID,
    payload: VendorStatusUpdate,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> VendorDetailOut:
    """Change vendor status with audit log."""
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot change vendor status")

    res = await db.execute(
        select(Vendor).where(
            Vendor.id == vendor_id,
            Vendor.company_id == tenant_ctx.company_id,
        )
    )
    vendor = res.scalar_one_or_none()
    if not vendor:
        raise NotFoundError("Vendor not found")

    old_status = vendor.status
    vendor.status = payload.status
    vendor.updated_at = utc_now()

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="status_change",
        entity_type="vendor",
        entity_id=vendor.id,
        before={"status": old_status},
        after={"status": vendor.status, "reason": payload.reason},
    )
    await db.commit()
    return await get_vendor(vendor_id, tenant_ctx, db)


# ------------------------------------------------------------------------------
# Contacts & Consents Endpoints
# ------------------------------------------------------------------------------


@router.get("/{vendor_id}/contacts", response_model=List[VendorContactOut])
async def list_vendor_contacts(
    vendor_id: uuid.UUID,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> List[VendorContactOut]:
    """List contacts for a vendor with consents."""
    vendor = await db.execute(
        select(Vendor).where(
            Vendor.id == vendor_id,
            Vendor.company_id == tenant_ctx.company_id,
        )
    )
    if not vendor.scalar_one_or_none():
        raise NotFoundError("Vendor not found")

    res = await db.execute(
        select(VendorContact)
        .where(VendorContact.vendor_id == vendor_id)
        .options(selectinload(VendorContact.consents))
        .order_by(VendorContact.is_primary.desc(), VendorContact.created_at.asc())
    )
    contacts = res.scalars().all()

    output = []
    for c in contacts:
        c_dict = {
            "id": c.id,
            "vendor_id": c.vendor_id,
            "kind": c.kind,
            "value": c.value,
            "person_name": c.person_name,
            "role": c.role,
            "is_primary": c.is_primary,
            "is_valid": c.is_valid,
            "invalid_reason": c.invalid_reason,
            "last_verified_at": c.last_verified_at,
            "consents": [
                ContactConsentOut(
                    id=cs.id,
                    channel=cs.channel,
                    status=cs.status,
                    source=cs.source,
                    granted_at=cs.granted_at,
                    revoked_at=cs.revoked_at,
                    evidence_ref=cs.evidence_ref,
                    created_at=cs.created_at,
                )
                for cs in c.consents
            ],
            "created_at": c.created_at,
            "updated_at": c.updated_at,
        }
        if tenant_ctx.role == "viewer":
            c_dict = mask_contact_for_viewer(c_dict)
        output.append(VendorContactOut.model_validate(c_dict))

    return output


@router.post(
    "/{vendor_id}/contacts", response_model=VendorContactOut, status_code=status.HTTP_201_CREATED
)
async def create_vendor_contact(
    vendor_id: uuid.UUID,
    payload: VendorContactCreate,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> VendorContactOut:
    """Add a contact to a vendor with validation and consent."""
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot create contacts")

    vendor = await db.execute(
        select(Vendor).where(
            Vendor.id == vendor_id,
            Vendor.company_id == tenant_ctx.company_id,
        )
    )
    if not vendor.scalar_one_or_none():
        raise NotFoundError("Vendor not found")

    norm_val, is_valid, invalid_reason = validate_contact_value(payload.kind, payload.value)

    # If this contact is marked primary, unset existing primary contacts for this vendor
    if payload.is_primary:
        existing_contacts = await db.execute(
            select(VendorContact).where(VendorContact.vendor_id == vendor_id)
        )
        for ec in existing_contacts.scalars().all():
            ec.is_primary = False

    contact = VendorContact(
        vendor_id=vendor_id,
        kind=payload.kind,
        value=norm_val,
        person_name=payload.person_name,
        role=payload.role,
        is_primary=payload.is_primary,
        is_valid=is_valid,
        invalid_reason=invalid_reason,
        last_verified_at=utc_now() if is_valid else None,
    )
    db.add(contact)
    await db.flush()

    # Initial consent record
    consent = ContactConsent(
        contact_id=contact.id,
        channel=payload.kind,
        status="granted" if is_valid else "unknown",
        source=payload.consent_source or "staff_entry",
        granted_at=utc_now() if is_valid else None,
    )
    db.add(consent)
    await db.flush()

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="create",
        entity_type="vendor_contact",
        entity_id=contact.id,
        after={
            "vendor_id": str(vendor_id),
            "kind": contact.kind,
            "value": contact.value,
            "is_valid": contact.is_valid,
            "is_primary": contact.is_primary,
        },
    )
    await db.commit()

    return VendorContactOut(
        id=contact.id,
        vendor_id=contact.vendor_id,
        kind=contact.kind,
        value=contact.value,
        person_name=contact.person_name,
        role=contact.role,
        is_primary=contact.is_primary,
        is_valid=contact.is_valid,
        invalid_reason=contact.invalid_reason,
        last_verified_at=contact.last_verified_at,
        consents=[
            ContactConsentOut(
                id=consent.id,
                channel=consent.channel,
                status=consent.status,
                source=consent.source,
                granted_at=consent.granted_at,
                revoked_at=consent.revoked_at,
                evidence_ref=consent.evidence_ref,
                created_at=consent.created_at,
            )
        ],
        created_at=contact.created_at,
        updated_at=contact.updated_at,
    )


@router.patch("/{vendor_id}/contacts/{contact_id}", response_model=VendorContactOut)
async def update_vendor_contact(
    vendor_id: uuid.UUID,
    contact_id: uuid.UUID,
    payload: VendorContactUpdate,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> VendorContactOut:
    """
    Update a contact.
    F33: If phone is updated, previous consents are revoked, requiring fresh consent.
    """
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot modify contacts")

    res = await db.execute(
        select(VendorContact)
        .where(
            VendorContact.id == contact_id,
            VendorContact.vendor_id == vendor_id,
        )
        .options(selectinload(VendorContact.consents))
    )
    contact = res.scalar_one_or_none()
    if not contact:
        raise NotFoundError("Contact not found")

    old_val = contact.value
    phone_changed = False

    if payload.value is not None and payload.value != contact.value:
        norm_val, is_valid, invalid_reason = validate_contact_value(
            payload.kind or contact.kind, payload.value
        )
        contact.value = norm_val
        contact.is_valid = is_valid
        contact.invalid_reason = invalid_reason
        phone_changed = True

    if payload.person_name is not None:
        contact.person_name = payload.person_name
    if payload.role is not None:
        contact.role = payload.role
    if payload.is_primary is not None:
        contact.is_primary = payload.is_primary
        if contact.is_primary:
            existing = await db.execute(
                select(VendorContact).where(
                    VendorContact.vendor_id == vendor_id,
                    VendorContact.id != contact_id,
                )
            )
            for ec in existing.scalars().all():
                ec.is_primary = False
    if payload.is_valid is not None:
        contact.is_valid = payload.is_valid
    if payload.invalid_reason is not None:
        contact.invalid_reason = payload.invalid_reason

    contact.updated_at = utc_now()

    # F33: When phone is changed, revoke old consents and add fresh consent with status="unknown"
    if phone_changed:
        for cs in contact.consents:
            cs.status = "revoked"
            cs.revoked_at = utc_now()

        fresh_consent = ContactConsent(
            contact_id=contact.id,
            channel=contact.kind,
            status="unknown",
            source="staff_entry",
            evidence_ref=f"Phone changed from {old_val} to {contact.value}",
        )
        db.add(fresh_consent)

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="update",
        entity_type="vendor_contact",
        entity_id=contact.id,
        before={"value": old_val},
        after={"value": contact.value, "phone_changed": phone_changed},
    )
    await db.commit()

    # Reload
    updated_res = await db.execute(
        select(VendorContact)
        .where(VendorContact.id == contact_id)
        .options(selectinload(VendorContact.consents))
    )
    updated = updated_res.scalar_one()

    return VendorContactOut(
        id=updated.id,
        vendor_id=updated.vendor_id,
        kind=updated.kind,
        value=updated.value,
        person_name=updated.person_name,
        role=updated.role,
        is_primary=updated.is_primary,
        is_valid=updated.is_valid,
        invalid_reason=updated.invalid_reason,
        last_verified_at=updated.last_verified_at,
        consents=[
            ContactConsentOut(
                id=cs.id,
                channel=cs.channel,
                status=cs.status,
                source=cs.source,
                granted_at=cs.granted_at,
                revoked_at=cs.revoked_at,
                evidence_ref=cs.evidence_ref,
                created_at=cs.created_at,
            )
            for cs in updated.consents
        ],
        created_at=updated.created_at,
        updated_at=updated.updated_at,
    )


@router.delete("/{vendor_id}/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vendor_contact(
    vendor_id: uuid.UUID,
    contact_id: uuid.UUID,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Delete a contact."""
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot delete contacts")

    res = await db.execute(
        select(VendorContact).where(
            VendorContact.id == contact_id,
            VendorContact.vendor_id == vendor_id,
        )
    )
    contact = res.scalar_one_or_none()
    if not contact:
        raise NotFoundError("Contact not found")

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="delete",
        entity_type="vendor_contact",
        entity_id=contact.id,
        after={"vendor_id": str(vendor_id), "value": contact.value, "kind": contact.kind},
    )
    await db.delete(contact)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{vendor_id}/contacts/{contact_id}/consents", response_model=ContactConsentOut)
async def update_contact_consent(
    vendor_id: uuid.UUID,
    contact_id: uuid.UUID,
    payload: ConsentUpdateIn,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> ContactConsentOut:
    """
    Update consent per channel (F03, F33).
    Honour opt-out immediately and permanently.
    """
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot modify consents")

    contact_res = await db.execute(
        select(VendorContact).where(
            VendorContact.id == contact_id,
            VendorContact.vendor_id == vendor_id,
        )
    )
    contact = contact_res.scalar_one_or_none()
    if not contact:
        raise NotFoundError("Contact not found")

    consent_res = await db.execute(
        select(ContactConsent).where(
            ContactConsent.contact_id == contact_id,
            ContactConsent.channel == payload.channel,
        )
    )
    consent = consent_res.scalar_one_or_none()

    now = utc_now()
    if consent:
        consent.status = payload.status
        consent.source = payload.source
        consent.evidence_ref = payload.evidence_ref
        if payload.status == "granted":
            consent.granted_at = now
            consent.revoked_at = None
        elif payload.status == "revoked":
            # F03: Opt-out honoured immediately
            consent.revoked_at = now
    else:
        consent = ContactConsent(
            contact_id=contact_id,
            channel=payload.channel,
            status=payload.status,
            source=payload.source,
            evidence_ref=payload.evidence_ref,
            granted_at=now if payload.status == "granted" else None,
            revoked_at=now if payload.status == "revoked" else None,
        )
        db.add(consent)

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="consent_update",
        entity_type="contact_consent",
        entity_id=contact_id,
        after={
            "channel": payload.channel,
            "status": payload.status,
            "source": payload.source,
            "evidence_ref": payload.evidence_ref,
        },
    )
    await db.commit()

    return ContactConsentOut(
        id=consent.id,
        channel=consent.channel,
        status=consent.status,
        source=consent.source,
        granted_at=consent.granted_at,
        revoked_at=consent.revoked_at,
        evidence_ref=consent.evidence_ref,
        created_at=consent.created_at,
    )


# ------------------------------------------------------------------------------
# Vendor Import Endpoints
# ------------------------------------------------------------------------------


@router.post("/import/preview", response_model=VendorImportPreviewOut)
async def preview_vendor_import(
    file: UploadFile = File(...),
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> VendorImportPreviewOut:
    """
    Parse uploaded CSV or Excel file, validate rows, detect duplicates, and return preview.
    """
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot import vendors")

    content = await file.read()
    if not content:
        raise ValidationError("Uploaded file is empty")

    filename = file.filename or "upload.csv"
    if filename.endswith(".xlsx") or filename.endswith(".xls"):
        try:
            headers, data_rows = parse_excel_stream(content)
        except Exception as e:
            raise ValidationError(f"Failed to parse Excel file: {str(e)}") from e
    else:
        try:
            headers, data_rows = parse_csv_stream(content)
        except Exception as e:
            raise ValidationError(f"Failed to parse CSV file: {str(e)}") from e

    if not headers or not data_rows:
        raise ValidationError("File contains no data rows")

    # Fetch existing GSTINs for this company
    existing_gstin_res = await db.execute(
        select(Vendor.gstin).where(Vendor.company_id == tenant_ctx.company_id)
    )
    existing_gstins = set(existing_gstin_res.scalars().all())

    preview_res: ImportPreviewResult = process_import_rows(headers, data_rows, existing_gstins)

    import_id = str(uuid.uuid4())
    _IMPORT_SESSIONS[import_id] = {
        "company_id": tenant_ctx.company_id,
        "user_id": tenant_ctx.user_id,
        "preview_result": preview_res,
        "created_at": utc_now(),
    }

    return VendorImportPreviewOut(
        import_id=import_id,
        total_rows=preview_res.total_rows,
        valid_rows_count=preview_res.valid_rows_count,
        error_rows_count=preview_res.error_rows_count,
        duplicate_rows_count=preview_res.duplicate_rows_count,
        pan_groups_count=preview_res.pan_groups_count,
        preview_rows=preview_res.preview_rows,
        errors=[
            ImportRowErrorOut(
                row_number=e.row_number,
                column=e.column,
                message=e.message,
                raw_value=e.raw_value,
            )
            for e in preview_res.errors[:100]  # First 100 errors in JSON response
        ],
    )


@router.post("/import/commit", response_model=VendorImportCommitOut)
async def commit_vendor_import(
    payload: VendorImportCommitIn,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
    db: AsyncSession = Depends(get_db),
) -> VendorImportCommitOut:
    """
    Commit valid rows from a previewed import session.
    """
    if tenant_ctx.role == "viewer":
        raise ForbiddenError("Viewers cannot import vendors")

    session = _IMPORT_SESSIONS.get(payload.import_id)
    if not session:
        raise NotFoundError("Import session expired or not found")

    if session["company_id"] != tenant_ctx.company_id:
        raise ForbiddenError("Import session belongs to another company")

    preview: ImportPreviewResult = session["preview_result"]
    imported_count = 0
    skipped_count = 0

    for row_dict in preview.raw_rows:
        if (
            not row_dict.get("is_valid")
            or row_dict.get("is_duplicate_in_file")
            or row_dict.get("is_existing_in_db")
        ):
            skipped_count += 1
            continue

        clean_gstin = row_dict["gstin"]
        vendor = Vendor(
            company_id=tenant_ctx.company_id,
            name=row_dict["name"],
            gstin=clean_gstin,
            pan=row_dict["pan"],
            state_code=row_dict["state_code"],
            filing_frequency=row_dict.get("filing_frequency", "monthly"),
            preferred_language=row_dict.get("preferred_language", "en"),
            is_sensitive=row_dict.get("is_sensitive", False),
            status="active",
        )
        db.add(vendor)
        await db.flush()

        # Add phone contact
        phone = row_dict.get("phone")
        if phone:
            contact = VendorContact(
                vendor_id=vendor.id,
                kind="whatsapp",
                value=phone,
                person_name=row_dict.get("contact_person"),
                is_primary=True,
                is_valid=True,
                last_verified_at=utc_now(),
            )
            db.add(contact)
            await db.flush()

            consent = ContactConsent(
                contact_id=contact.id,
                channel="whatsapp",
                status="granted",
                source=row_dict.get("consent_source", "import"),
                granted_at=utc_now(),
            )
            db.add(consent)

        # Add email contact
        email = row_dict.get("email")
        if email:
            contact_email = VendorContact(
                vendor_id=vendor.id,
                kind="email",
                value=email,
                person_name=row_dict.get("contact_person"),
                is_primary=phone is None,
                is_valid=True,
                last_verified_at=utc_now(),
            )
            db.add(contact_email)
            await db.flush()

            consent_email = ContactConsent(
                contact_id=contact_email.id,
                channel="email",
                status="granted",
                source=row_dict.get("consent_source", "import"),
                granted_at=utc_now(),
            )
            db.add(consent_email)

        imported_count += 1

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="import",
        entity_type="vendor",
        entity_id=None,
        after={
            "import_id": payload.import_id,
            "imported_count": imported_count,
            "skipped_count": skipped_count,
        },
    )
    await db.commit()

    # Clean up session
    _IMPORT_SESSIONS.pop(payload.import_id, None)

    return VendorImportCommitOut(
        imported_count=imported_count,
        skipped_count=skipped_count,
        total_processed=imported_count + skipped_count,
        message=f"Successfully imported {imported_count} vendors ({skipped_count} skipped)",
    )


@router.get("/import/{import_id}/errors")
async def download_import_errors(
    import_id: str,
    tenant_ctx: TenantContext = Depends(require_permission_dep("vendors_manage")),
) -> Response:
    """Download CSV error report for a previewed import."""
    session = _IMPORT_SESSIONS.get(import_id)
    if not session:
        raise NotFoundError("Import session expired or not found")

    if session["company_id"] != tenant_ctx.company_id:
        raise ForbiddenError("Import session belongs to another company")

    preview: ImportPreviewResult = session["preview_result"]
    csv_data = generate_error_csv(preview.errors, preview.raw_rows)

    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="vendor_import_errors_{import_id[:8]}.csv"'
        },
    )
