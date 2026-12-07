"""
Pydantic schemas for Reconciliation Runs, Results, Decisions, and Diffs (Phase P7).
"""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class ReconRunCreateIn(BaseModel):
    period: date
    books_upload_id: Optional[uuid.UUID] = None
    gstr2b_upload_id: Optional[uuid.UUID] = None
    dry_run: bool = False
    use_posting_date_fallback: bool = False


class ReconInvoiceSnapshot(BaseModel):
    id: uuid.UUID
    gstin: str
    pan: str
    inv_no_raw: str
    inv_no_norm: str
    inv_date: date
    taxable: Decimal
    igst: Decimal
    cgst: Decimal
    sgst: Decimal
    cess: Decimal
    total: Decimal
    doc_type: str
    pos: Optional[str] = None
    reverse_charge: bool = False


class ReconResultOut(BaseModel):
    id: uuid.UUID
    run_id: uuid.UUID
    books_invoice_id: Optional[uuid.UUID] = None
    gstr2b_invoice_id: Optional[uuid.UUID] = None
    category: str
    reasons: List[str] = Field(default_factory=list)
    score: Optional[Decimal] = None
    pass_no: Optional[int] = None
    diff: Optional[Dict[str, Any]] = None
    review_status: str = "none"
    reviewed_by: Optional[uuid.UUID] = None
    reviewed_at: Optional[datetime] = None
    vendor_name: Optional[str] = None
    books_invoice: Optional[ReconInvoiceSnapshot] = None
    gstr2b_invoice: Optional[ReconInvoiceSnapshot] = None


class ReconRunOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    period: date
    books_upload_id: Optional[uuid.UUID] = None
    gstr2b_upload_id: Optional[uuid.UUID] = None
    books_upload_version: Optional[int] = None
    gstr2b_upload_version: Optional[int] = None
    settings_snapshot: Dict[str, Any] = Field(default_factory=dict)
    status: str
    summary: Optional[Dict[str, Any]] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    triggered_by: Optional[uuid.UUID] = None
    created_at: datetime
    dry_run: bool = False
    dry_run_results: Optional[List[ReconResultOut]] = None


class VendorGroupSummaryOut(BaseModel):
    gstin: str
    pan: str
    vendor_name: str
    row_count: int
    total_taxable: Decimal
    total_itc: Decimal
    total_amount: Decimal


class ReconResultsPageOut(BaseModel):
    items: List[ReconResultOut]
    total: int
    page: int
    page_size: int
    total_pages: int
    grouped_by_vendor: Optional[List[VendorGroupSummaryOut]] = None


class ReconDecisionIn(BaseModel):
    decision: Literal["match", "not_match", "duplicate", "cancelled"]
    reason: Optional[str] = None


class ReconDecisionOut(BaseModel):
    result_id: uuid.UUID
    decision: str
    review_status: str
    decision_id: Optional[uuid.UUID] = None
    persisted: bool = True


class ReconDiffOut(BaseModel):
    run_id: uuid.UUID
    previous_run_id: Optional[uuid.UUID] = None
    current_2b_version: Optional[int] = None
    previous_2b_version: Optional[int] = None
    newly_matched: int = 0
    newly_missing_in_2b: int = 0
    resolved_count: int = 0
    changed_items: List[Dict[str, Any]] = Field(default_factory=list)
