"""
Pure domain types for the Reconciliation Engine (`services/recon/core`).
Zero I/O imports. Strictly typed for `mypy --strict`.
"""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any, Dict, Literal, Optional, Tuple

DocType = Literal["invoice", "credit_note", "debit_note"]
VendorStatus = Literal["active", "composition", "unregistered", "gstin_inactive", "blocked"]
FilingFrequency = Literal["monthly", "qrmp"]
ResultCategory = Literal[
    "matched",
    "missing_in_2b",
    "missing_in_books",
    "mismatch",
    "probable",
    "excluded",
    "itc_not_available",
    "duplicate",
    "not_due",
]
ReconDecisionType = Literal["match", "not_match", "duplicate", "cancelled"]
ItcDeadlineMode = Literal["nov_30", "annual_return"]


@dataclass(frozen=True)
class BooksRow:
    id: str
    gstin: str
    pan: str
    inv_no_raw: str
    inv_no_norm: str
    inv_no_core: str
    inv_date: date
    fy: str
    taxable: Decimal
    igst: Decimal
    cgst: Decimal
    sgst: Decimal
    cess: Decimal
    total: Decimal
    doc_type: DocType = "invoice"
    posting_date: Optional[date] = None
    voucher_no: Optional[str] = None
    party_name: Optional[str] = None
    pos: Optional[str] = None
    reverse_charge: bool = False
    is_cancelled: bool = False
    is_import: bool = False
    is_foreign_currency: bool = False
    paid_date: Optional[date] = None
    period: Optional[date] = None
    flags: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Gstr2bRow:
    id: str
    gstin: str
    pan: str
    inv_no_raw: str
    inv_no_norm: str
    inv_no_core: str
    inv_date: date
    fy: str
    taxable: Decimal
    igst: Decimal
    cgst: Decimal
    sgst: Decimal
    cess: Decimal
    total: Decimal
    doc_type: DocType = "invoice"
    source_section: str = "b2b"
    period: Optional[date] = None
    supplier_filing_period: Optional[date] = None
    supplier_filing_date: Optional[date] = None
    itc_available: bool = True
    itc_reason: Optional[str] = None
    pos: Optional[str] = None
    reverse_charge: bool = False
    original_ref: Optional[str] = None
    party_name: Optional[str] = None
    flags: Tuple[str, ...] = ()


@dataclass(frozen=True)
class VendorInfo:
    gstin: str
    pan: str
    status: VendorStatus = "active"
    filing_frequency: FilingFrequency = "monthly"
    is_sensitive: bool = False


@dataclass(frozen=True)
class ReconDecisionInput:
    books_key: Optional[str]
    gstr2b_key: Optional[str]
    decision: ReconDecisionType
    reason: str = ""


@dataclass(frozen=True)
class ReconSettings:
    """Per-company reconciliation settings with Section 8.0 defaults."""

    amount_tolerance_total: Decimal = Decimal("1.00")
    taxable_value_tolerance: Decimal = Decimal("1.00")
    inv_no_fuzzy_threshold: float = 0.90
    probable_match_date_window_days: int = 5
    look_back_window_months: int = 6
    grace_days: int = 2
    use_posting_date_fallback: bool = False
    itc_deadline_mode: ItcDeadlineMode = "nov_30"
    annual_return_date: Optional[date] = None
    gstr2b_generation_date: Optional[date] = None


@dataclass(frozen=True)
class ReconResultRecord:
    books_invoice_id: Optional[str]
    gstr2b_invoice_id: Optional[str]
    category: ResultCategory
    reasons: Tuple[str, ...]
    score: Decimal
    pass_no: int
    diff: Dict[str, Any] = field(default_factory=dict)
    paired_books_ids: Tuple[str, ...] = ()
    paired_gstr2b_ids: Tuple[str, ...] = ()
    flags: Tuple[str, ...] = ()
    itc_at_risk: Decimal = Decimal("0.00")
    itc_deadline: Optional[date] = None
    payment_180_flag: Optional[str] = None


@dataclass(frozen=True)
class VendorExposure:
    pan_or_gstin: str
    gstins: Tuple[str, ...]
    gross_itc_at_risk: Decimal
    unmatched_credit_notes: Decimal
    net_itc_at_risk: Decimal
    priority_score: Decimal
    chase_eligible_from: Optional[date]
    has_lapse_risk: bool
    gstin_inactive: bool


@dataclass(frozen=True)
class ReconSummary:
    matched: int
    missing_in_2b: int
    missing_in_books: int
    mismatch: int
    probable: int
    excluded: int
    itc_not_available: int
    duplicate: int
    not_due: int
    total_books: int
    total_gstr2b: int
    nil_ignored_count: int
    total_itc_at_risk: Decimal


@dataclass(frozen=True)
class ReconOutput:
    results: Tuple[ReconResultRecord, ...]
    summary: ReconSummary
    vendor_exposures: Dict[str, VendorExposure]
    dry_run: bool = False
