"""
SQLAlchemy 2 Models for 7teen ITC Follow-up Portal.
Defines all 37 tables from Section 6 of MASTER.md.
"""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    ARRAY,
    BigInteger,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utc_now

# ==============================================================================
# SECTION 6.1: Tenancy and Identity
# ==============================================================================

CompanyStatus = SQLEnum(
    "trial",
    "active",
    "past_due",
    "suspended",
    "closed",
    name="company_status_enum",
)

MembershipRole = SQLEnum(
    "admin",
    "accounts",
    "purchase",
    "viewer",
    name="membership_role_enum",
)


class Company(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    legal_name: Mapped[str] = mapped_column(String(255), nullable=False)
    gstin: Mapped[str] = mapped_column(String(15), nullable=False)
    pan: Mapped[str] = mapped_column(String(10), nullable=False)
    fy_start_month: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
    plan_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("plans.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(CompanyStatus, default="trial", nullable=False)
    settings: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    feature_flags: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Relationships
    memberships = relationship("Membership", back_populates="company", cascade="all, delete-orphan")
    vendors = relationship("Vendor", back_populates="company", cascade="all, delete-orphan")


class Profile(Base, TimestampMixin):
    __tablename__ = "profiles"

    # id matches auth.users.id
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    language: Mapped[str] = mapped_column(String(16), default="en", nullable=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    memberships = relationship("Membership", back_populates="profile", cascade="all, delete-orphan")


class Membership(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "memberships"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(MembershipRole, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)

    company = relationship("Company", back_populates="memberships")
    profile = relationship("Profile", back_populates="memberships")

    __table_args__ = (Index("uq_memberships_company_user", "company_id", "user_id", unique=True),)


class Invite(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "invites"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    accepted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    invited_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )


class PlatformAdmin(Base):
    __tablename__ = "platform_admins"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("profiles.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class ImpersonationSession(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "impersonation_sessions"

    admin_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


# ==============================================================================
# SECTION 6.2: Vendors and Contacts
# ==============================================================================

VendorStatus = SQLEnum(
    "active",
    "composition",
    "unregistered",
    "gstin_inactive",
    "blocked",
    name="vendor_status_enum",
)

FilingFrequency = SQLEnum(
    "monthly",
    "qrmp",
    name="filing_frequency_enum",
)

PreferredLanguage = SQLEnum(
    "en",
    "hi",
    "mr",
    name="preferred_language_enum",
)

ContactKind = SQLEnum(
    "whatsapp",
    "phone",
    "email",
    name="contact_kind_enum",
)

ConsentStatus = SQLEnum(
    "granted",
    "revoked",
    "unknown",
    name="consent_status_enum",
)

ConsentSource = SQLEnum(
    "import",
    "vendor_reply",
    "staff_entry",
    "link_page",
    name="consent_source_enum",
)


class Vendor(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "vendors"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    gstin: Mapped[str] = mapped_column(String(15), nullable=False)
    pan: Mapped[str] = mapped_column(String(10), nullable=False)
    state_code: Mapped[str] = mapped_column(String(2), nullable=False)
    status: Mapped[str] = mapped_column(VendorStatus, default="active", nullable=False)
    filing_frequency: Mapped[str] = mapped_column(
        FilingFrequency, default="monthly", nullable=False
    )
    preferred_language: Mapped[str] = mapped_column(PreferredLanguage, default="en", nullable=False)
    is_sensitive: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    owner_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    company = relationship("Company", back_populates="vendors")
    contacts = relationship("VendorContact", back_populates="vendor", cascade="all, delete-orphan")
    cases = relationship("Case", back_populates="vendor", cascade="all, delete-orphan")

    __table_args__ = (
        Index("uq_vendors_company_gstin", "company_id", "gstin", unique=True),
        Index("ix_vendors_company_pan", "company_id", "pan"),
    )


class VendorContact(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "vendor_contacts"

    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    kind: Mapped[str] = mapped_column(ContactKind, nullable=False)
    value: Mapped[str] = mapped_column(String(255), nullable=False)
    person_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    role: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_valid: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    invalid_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    vendor = relationship("Vendor", back_populates="contacts")
    consents = relationship(
        "ContactConsent", back_populates="contact", cascade="all, delete-orphan"
    )


class ContactConsent(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "contact_consents"

    contact_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("vendor_contacts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(ConsentStatus, default="unknown", nullable=False)
    source: Mapped[str] = mapped_column(ConsentSource, nullable=False)
    granted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    evidence_ref: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    contact = relationship("VendorContact", back_populates="consents")


# ==============================================================================
# SECTION 6.3: Uploads and Invoices
# ==============================================================================

UploadKind = SQLEnum("books", "gstr2b", name="upload_kind_enum")
UploadStatus = SQLEnum(
    "uploaded",
    "mapped",
    "validated",
    "parsing",
    "parsed",
    "failed",
    "superseded",
    name="upload_status_enum",
)
DocType = SQLEnum("invoice", "credit_note", "debit_note", name="doc_type_enum")
SourceSection = SQLEnum("b2b", "b2ba", "cdnr", "cdnra", "isd", "impg", name="source_section_enum")


class Upload(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "uploads"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    kind: Mapped[str] = mapped_column(UploadKind, nullable=False)
    period: Mapped[date] = mapped_column(Date, nullable=False)  # first of month
    source_format: Mapped[str] = mapped_column(String(32), nullable=False)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[str] = mapped_column(UploadStatus, default="uploaded", nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    supersedes_upload_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("uploads.id", ondelete="SET NULL"), nullable=True
    )
    row_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_summary: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    uploaded_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )

    __table_args__ = (
        Index(
            "uq_uploads_company_kind_period_sha",
            "company_id",
            "kind",
            "period",
            "sha256",
            unique=True,
        ),
    )


class MappingPreset(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "mapping_presets"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    mapping: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    header_signature: Mapped[str] = mapped_column(String(64), nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )


class BooksInvoice(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "books_invoices"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    upload_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False, index=True
    )
    vendor_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="SET NULL"), nullable=True
    )
    gstin: Mapped[str] = mapped_column(String(15), nullable=False)
    pan: Mapped[str] = mapped_column(String(10), nullable=False)
    voucher_no: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    inv_no_raw: Mapped[str] = mapped_column(String(128), nullable=False)
    inv_no_norm: Mapped[str] = mapped_column(String(128), nullable=False)
    inv_no_core: Mapped[str] = mapped_column(String(128), nullable=False)
    inv_date: Mapped[date] = mapped_column(Date, nullable=False)
    posting_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    fy: Mapped[str] = mapped_column(String(16), nullable=False)
    taxable: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    doc_type: Mapped[str] = mapped_column(DocType, default="invoice", nullable=False)
    flags: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    paid_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    raw: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    row_number: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    __table_args__ = (
        Index("ix_books_company_gstin_invnorm", "company_id", "gstin", "inv_no_norm"),
        Index("ix_books_company_pan_invcore", "company_id", "pan", "inv_no_core"),
        Index("ix_books_company_upload", "company_id", "upload_id"),
        Index("ix_books_company_date", "company_id", "inv_date"),
    )


class Gstr2bInvoice(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "gstr2b_invoices"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    upload_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False, index=True
    )
    vendor_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="SET NULL"), nullable=True
    )
    gstin: Mapped[str] = mapped_column(String(15), nullable=False)
    pan: Mapped[str] = mapped_column(String(10), nullable=False)
    voucher_no: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    inv_no_raw: Mapped[str] = mapped_column(String(128), nullable=False)
    inv_no_norm: Mapped[str] = mapped_column(String(128), nullable=False)
    inv_no_core: Mapped[str] = mapped_column(String(128), nullable=False)
    inv_date: Mapped[date] = mapped_column(Date, nullable=False)
    posting_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    fy: Mapped[str] = mapped_column(String(16), nullable=False)
    taxable: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    igst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    cgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    sgst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    cess: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    doc_type: Mapped[str] = mapped_column(DocType, default="invoice", nullable=False)
    flags: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    paid_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    raw: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    row_number: Mapped[int] = mapped_column(Integer, nullable=False)

    source_section: Mapped[str] = mapped_column(SourceSection, nullable=False)
    supplier_filing_period: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    supplier_filing_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    itc_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    itc_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    pos: Mapped[Optional[str]] = mapped_column(String(2), nullable=True)
    reverse_charge: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    original_ref: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    __table_args__ = (
        Index("ix_gstr2b_company_gstin_invnorm", "company_id", "gstin", "inv_no_norm"),
        Index("ix_gstr2b_company_pan_invcore", "company_id", "pan", "inv_no_core"),
        Index("ix_gstr2b_company_upload", "company_id", "upload_id"),
        Index("ix_gstr2b_company_date", "company_id", "inv_date"),
    )


# ==============================================================================
# SECTION 6.4: Reconciliation
# ==============================================================================

ReconCategory = SQLEnum(
    "matched",
    "missing_in_2b",
    "missing_in_books",
    "mismatch",
    "probable",
    "excluded",
    "itc_not_available",
    "duplicate",
    "not_due",
    name="recon_category_enum",
)

ReviewStatus = SQLEnum(
    "none",
    "pending",
    "confirmed",
    "rejected",
    name="review_status_enum",
)

ReconDecisionEnum = SQLEnum(
    "match",
    "not_match",
    "duplicate",
    "cancelled",
    name="recon_decision_enum",
)


class ReconRun(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "recon_runs"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    period: Mapped[date] = mapped_column(Date, nullable=False)
    books_upload_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("uploads.id", ondelete="SET NULL"), nullable=True
    )
    gstr2b_upload_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("uploads.id", ondelete="SET NULL"), nullable=True
    )
    settings_snapshot: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="running", nullable=False)
    summary: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    triggered_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    results = relationship("ReconResult", back_populates="run", cascade="all, delete-orphan")


class ReconResult(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "recon_results"

    run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("recon_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    books_invoice_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("books_invoices.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    gstr2b_invoice_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("gstr2b_invoices.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    category: Mapped[str] = mapped_column(ReconCategory, nullable=False, index=True)
    reasons: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    score: Mapped[Optional[Decimal]] = mapped_column(Numeric(4, 3), nullable=True)
    pass_no: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    diff: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    review_status: Mapped[str] = mapped_column(ReviewStatus, default="none", nullable=False)
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    run = relationship("ReconRun", back_populates="results")


class ReconDecision(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "recon_decisions"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    books_key: Mapped[str] = mapped_column(String(255), nullable=False)
    gstr2b_key: Mapped[str] = mapped_column(String(255), nullable=False)
    decision: Mapped[str] = mapped_column(ReconDecisionEnum, nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decided_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    __table_args__ = (
        Index(
            "uq_recon_decisions_company_keys", "company_id", "books_key", "gstr2b_key", unique=True
        ),
    )


# ==============================================================================
# SECTION 6.5: Cases, Follow-up and Communication
# ==============================================================================

CaseStatus = SQLEnum(
    "not_contacted",
    "contacted",
    "replied",
    "promised",
    "claims_filed",
    "disputed",
    "callback_requested",
    "escalated",
    "blocked_no_contact",
    "resolved",
    "closed",
    name="case_status_enum",
)

CaseLineStatus = SQLEnum("open", "resolved", "excluded", name="case_line_status_enum")
ActorType = SQLEnum("system", "user", "vendor", "ai", "platform_admin", name="actor_type_enum")
TaskStatus = SQLEnum(
    "pending_approval",
    "queued",
    "sending",
    "sent",
    "delivered",
    "read",
    "failed",
    "skipped",
    "cancelled",
    name="task_status_enum",
)
MessageDirection = SQLEnum("out", "in", name="message_direction_enum")
CallOutcome = SQLEnum(
    "answered",
    "no_answer",
    "busy",
    "voicemail",
    "wrong_number",
    "failed",
    "dropped",
    name="call_outcome_enum",
)
ExtractionSourceType = SQLEnum("message", "call", name="extraction_source_type_enum")
PromiseSource = SQLEnum("message", "call", "link", "staff", name="promise_source_enum")
TemplatePurpose = SQLEnum(
    "first_reminder",
    "followup",
    "promise_check",
    "escalation",
    "info_reply",
    "callback_ack",
    "thanks",
    name="template_purpose_enum",
)


class Case(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "cases"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    kind: Mapped[str] = mapped_column(String(32), default="vendor_gst", nullable=False)
    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(CaseStatus, default="not_contacted", nullable=False)
    priority_score: Mapped[Decimal] = mapped_column(
        Numeric(6, 2), default=Decimal("0.00"), nullable=False
    )
    itc_at_risk: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), default=Decimal("0.00"), nullable=False
    )
    itc_deadline: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    broken_promises: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    paused: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    paused_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    takeover_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    owner_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    next_action_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_contact_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    promised_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    resolution_type: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    vendor = relationship("Vendor", back_populates="cases")
    lines = relationship("CaseLine", back_populates="case", cascade="all, delete-orphan")
    events = relationship("CaseEvent", back_populates="case", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="case", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="case", cascade="all, delete-orphan")
    calls = relationship("Call", back_populates="case", cascade="all, delete-orphan")
    promises = relationship("Promise", back_populates="case", cascade="all, delete-orphan")

    __table_args__ = (
        # Partial unique index: exactly one open case per (company_id, vendor_id, kind)
        Index(
            "uq_cases_company_vendor_kind_open",
            "company_id",
            "vendor_id",
            "kind",
            unique=True,
            postgresql_where=(status.notin_(["resolved", "closed"])),
        ),
    )


class CaseLine(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "case_lines"

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    books_invoice_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("books_invoices.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(CaseLineStatus, default="open", nullable=False)
    resolved_by_run_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("recon_runs.id", ondelete="SET NULL"), nullable=True
    )
    resolved_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    case = relationship("Case", back_populates="lines")


class CaseEvent(Base, UUIDPrimaryKeyMixin):
    """Append-only case audit event log."""

    __tablename__ = "case_events"

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    from_status: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    to_status: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    payload: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    actor_type: Mapped[str] = mapped_column(ActorType, nullable=False)
    actor_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    case = relationship("Case", back_populates="events")


class Campaign(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "campaigns"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    case_selection: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    channels: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    ladder: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    schedule: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    approval_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    started_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    undo_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class Task(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "tasks"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    campaign_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True
    )
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    template_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    template_version: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    scheduled_for: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        TaskStatus, default="pending_approval", nullable=False, index=True
    )
    attempt_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    provider: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    provider_ref: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    locked_by: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    locked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    case = relationship("Case", back_populates="tasks")


class Message(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "messages"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    contact_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendor_contacts.id", ondelete="SET NULL"), nullable=True
    )
    direction: Mapped[str] = mapped_column(MessageDirection, nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(16), default="en", nullable=False)
    template_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    task_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True
    )
    provider_msg_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, unique=True)
    status: Mapped[str] = mapped_column(String(32), default="sent", nullable=False)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    raw: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    case = relationship("Case", back_populates="messages")
    attachments = relationship(
        "MessageAttachment", back_populates="message", cascade="all, delete-orphan"
    )


class MessageAttachment(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "message_attachments"

    message_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("messages.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    mime: Mapped[str] = mapped_column(String(128), nullable=False)
    size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    message = relationship("Message", back_populates="attachments")


class Call(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "calls"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    contact_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendor_contacts.id", ondelete="SET NULL"), nullable=True
    )
    direction: Mapped[str] = mapped_column(String(16), default="out", nullable=False)
    provider_call_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, unique=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_s: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    outcome: Mapped[str] = mapped_column(CallOutcome, nullable=False)
    recording_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    transcript: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    disclosure_played: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cost: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    case = relationship("Case", back_populates="calls")


class Extraction(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "extractions"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_type: Mapped[str] = mapped_column(ExtractionSourceType, nullable=False)
    source_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    intent: Mapped[str] = mapped_column(String(64), nullable=False)
    promised_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    claimed_filed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    arn: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    dispute_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    language: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    confidence: Mapped[Decimal] = mapped_column(Numeric(4, 3), nullable=False)
    needs_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    model: Mapped[str] = mapped_column(String(64), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(32), nullable=False)
    raw: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    applied: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class Promise(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "promises"

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    promised_date: Mapped[date] = mapped_column(Date, nullable=False)
    source: Mapped[str] = mapped_column(PromiseSource, nullable=False)
    kept: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    checked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    case = relationship("Case", back_populates="promises")


class Template(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "templates"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    language: Mapped[str] = mapped_column(String(16), nullable=False)
    purpose: Mapped[str] = mapped_column(TemplatePurpose, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    current_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    provider_template_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    approval_status: Mapped[str] = mapped_column(String(32), default="approved", nullable=False)

    versions = relationship(
        "TemplateVersion", back_populates="template", cascade="all, delete-orphan"
    )


class TemplateVersion(Base, UUIDPrimaryKeyMixin):
    """Immutable/append-only template version history."""

    __tablename__ = "template_versions"

    template_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("templates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    variables: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    template = relationship("Template", back_populates="versions")

    __table_args__ = (Index("uq_template_versions_tpl_ver", "template_id", "version", unique=True),)


class Holiday(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "holidays"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    date: Mapped[date] = mapped_column(Date, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    __table_args__ = (Index("uq_holidays_company_date", "company_id", "date", unique=True),)


class WebhookEvent(Base, UUIDPrimaryKeyMixin):
    """Append-only webhook event audit log."""

    __tablename__ = "webhook_events"

    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    event_id: Mapped[str] = mapped_column(String(128), nullable=False)
    signature_valid: Mapped[bool] = mapped_column(Boolean, nullable=False)
    payload: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="received", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    __table_args__ = (
        Index("uq_webhook_events_provider_event", "provider", "event_id", unique=True),
    )


# ==============================================================================
# SECTION 6.6: Evidence, Alerts, Usage, Audit
# ==============================================================================

ProofRefType = SQLEnum(
    "message", "call", "email", "upload", "link_submission", name="proof_ref_type_enum"
)
UsageMetric = SQLEnum(
    "whatsapp_msg", "email", "voice_min", "llm_tokens", "storage_mb", name="usage_metric_enum"
)


class ProofRecord(Base, UUIDPrimaryKeyMixin):
    """Append-only proof vault record with hash chaining per case."""

    __tablename__ = "proof_records"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    ref_type: Mapped[str] = mapped_column(ProofRefType, nullable=False)
    ref_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    file_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    payload_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    file_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    prev_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    record_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    captured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class EvidencePack(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "evidence_packs"

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    generated_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True
    )
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    record_count: Mapped[int] = mapped_column(Integer, nullable=False)
    last_record_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class NotificationRule(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "notification_rules"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    event: Mapped[str] = mapped_column(String(64), nullable=False)
    channels: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    recipients: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Notification(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "notifications"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    event: Mapped[str] = mapped_column(String(64), nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    payload: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="unread", nullable=False)
    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class Plan(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Global system plans table."""

    __tablename__ = "plans"

    code: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    limits: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    price_info: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)


class UsageEvent(Base, UUIDPrimaryKeyMixin):
    """Append-only usage consumption event log."""

    __tablename__ = "usage_events"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    metric: Mapped[str] = mapped_column(UsageMetric, nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(10, 4), default=Decimal("0.0000"), nullable=False
    )
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    ref: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class AuditLog(Base, UUIDPrimaryKeyMixin):
    """Append-only system audit log per Section 6.6."""

    __tablename__ = "audit_logs"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    actor_type: Mapped[str] = mapped_column(ActorType, nullable=False)
    actor_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    before: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    after: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    ip: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    request_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    __table_args__ = (
        Index("ix_audit_logs_company_created", "company_id", "created_at"),
        Index("ix_audit_logs_company_entity", "company_id", "entity_type", "entity_id"),
    )
