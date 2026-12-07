"""
Pure Reconciliation Engine (`services/recon/core`).
Exports core types, normalisation utilities, and the deterministic `reconcile` function.
"""

from app.services.recon.core.dates import (
    check_180_day_rule,
    compute_chase_eligible_from,
    compute_itc_deadline,
    date_closeness,
    financial_year,
    gstr1_due_date_for_period,
    parse_date,
    to_ist_date,
)
from app.services.recon.core.gstin import (
    compute_gstin_checksum,
    is_single_char_typo,
    pan_from_gstin,
    state_code_from_gstin,
    validate_gstin,
)
from app.services.recon.core.matcher import reconcile
from app.services.recon.core.money import (
    ZERO_MONEY,
    amount_closeness,
    parse_money,
    quantize_money,
    within_tolerance,
)
from app.services.recon.core.normalise import (
    is_valid_invoice_no,
    normalise_invoice_no,
    sanitize_export_cell,
)
from app.services.recon.core.types import (
    BooksRow,
    DocType,
    FilingFrequency,
    Gstr2bRow,
    ReconDecisionInput,
    ReconOutput,
    ReconResultRecord,
    ReconSettings,
    ReconSummary,
    ResultCategory,
    VendorExposure,
    VendorInfo,
    VendorStatus,
)

__all__ = [
    "BooksRow",
    "DocType",
    "FilingFrequency",
    "Gstr2bRow",
    "ReconDecisionInput",
    "ReconOutput",
    "ReconResultRecord",
    "ReconSettings",
    "ReconSummary",
    "ResultCategory",
    "VendorExposure",
    "VendorInfo",
    "VendorStatus",
    "ZERO_MONEY",
    "amount_closeness",
    "check_180_day_rule",
    "compute_chase_eligible_from",
    "compute_gstin_checksum",
    "compute_itc_deadline",
    "date_closeness",
    "financial_year",
    "gstr1_due_date_for_period",
    "is_single_char_typo",
    "is_valid_invoice_no",
    "normalise_invoice_no",
    "pan_from_gstin",
    "parse_date",
    "parse_money",
    "quantize_money",
    "reconcile",
    "sanitize_export_cell",
    "state_code_from_gstin",
    "to_ist_date",
    "validate_gstin",
    "within_tolerance",
]
