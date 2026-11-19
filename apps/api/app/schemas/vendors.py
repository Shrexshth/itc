"""
Pydantic schemas for Vendors, Contacts, Consents, and Imports.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

# ------------------------------------------------------------------------------
# Contacts & Consents
# ------------------------------------------------------------------------------


class ContactConsentOut(BaseModel):
    id: uuid.UUID
    channel: str
    status: str
    source: str
    granted_at: Optional[datetime] = None
    revoked_at: Optional[datetime] = None
    evidence_ref: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VendorContactCreate(BaseModel):
    kind: str = Field(..., pattern=r"^(whatsapp|phone|email)$")
    value: str
    person_name: Optional[str] = None
    role: Optional[str] = None
    is_primary: bool = False
    consent_source: Optional[str] = "staff_entry"


class VendorContactUpdate(BaseModel):
    kind: Optional[str] = Field(None, pattern=r"^(whatsapp|phone|email)$")
    value: Optional[str] = None
    person_name: Optional[str] = None
    role: Optional[str] = None
    is_primary: Optional[bool] = None
    is_valid: Optional[bool] = None
    invalid_reason: Optional[str] = None


class VendorContactOut(BaseModel):
    id: uuid.UUID
    vendor_id: uuid.UUID
    kind: str
    value: str
    person_name: Optional[str] = None
    role: Optional[str] = None
    is_primary: bool
    is_valid: bool
    invalid_reason: Optional[str] = None
    last_verified_at: Optional[datetime] = None
    consents: List[ContactConsentOut] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConsentUpdateIn(BaseModel):
    channel: str = Field(..., pattern=r"^(whatsapp|email|voice|sms)$")
    status: str = Field(..., pattern=r"^(granted|revoked|unknown)$")
    source: str = Field(..., pattern=r"^(import|vendor_reply|staff_entry|link_page)$")
    evidence_ref: Optional[str] = None


# ------------------------------------------------------------------------------
# Vendors
# ------------------------------------------------------------------------------


class VendorCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    gstin: str = Field(..., min_length=15, max_length=15)
    filing_frequency: str = "monthly"
    preferred_language: str = "en"
    is_sensitive: bool = False
    owner_user_id: Optional[uuid.UUID] = None
    notes: Optional[str] = None
    primary_contact: Optional[VendorContactCreate] = None


class VendorUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    filing_frequency: Optional[str] = None
    preferred_language: Optional[str] = None
    is_sensitive: Optional[bool] = None
    owner_user_id: Optional[uuid.UUID] = None
    notes: Optional[str] = None


class VendorStatusUpdate(BaseModel):
    status: str = Field(..., pattern=r"^(active|composition|unregistered|gstin_inactive|blocked)$")
    reason: str = Field(..., min_length=3, max_length=255)


class VendorOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    name: str
    gstin: str
    pan: str
    state_code: str
    status: str
    filing_frequency: str
    preferred_language: str
    is_sensitive: bool
    owner_user_id: Optional[uuid.UUID] = None
    contact_status: str = "has_valid_contact"  # F01
    contacts_count: int = 0
    open_cases_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VendorDetailOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    name: str
    gstin: str
    pan: str
    state_code: str
    status: str
    filing_frequency: str
    preferred_language: str
    is_sensitive: bool
    owner_user_id: Optional[uuid.UUID] = None
    notes: Optional[str] = None
    contact_status: str = "has_valid_contact"  # F01
    contacts: List[VendorContactOut] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ------------------------------------------------------------------------------
# Vendor Import
# ------------------------------------------------------------------------------


class ImportRowErrorOut(BaseModel):
    row_number: int
    column: str
    message: str
    raw_value: Optional[str] = None


class VendorImportPreviewOut(BaseModel):
    import_id: str
    total_rows: int
    valid_rows_count: int
    error_rows_count: int
    duplicate_rows_count: int
    pan_groups_count: int
    preview_rows: List[Dict[str, Any]]
    errors: List[ImportRowErrorOut]


class VendorImportCommitIn(BaseModel):
    import_id: str


class VendorImportCommitOut(BaseModel):
    imported_count: int
    skipped_count: int
    total_processed: int
    message: str
