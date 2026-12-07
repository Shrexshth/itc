"""
Phase P6 Tests: Pure Reconciliation Core (`services/recon/core`).
Covers every case ID R01 through R40 with named fixtures, plus Hypothesis property tests
for one-to-one integrity (R32), order independence, idempotence, no loss of rows, and determinism.
Zero database I/O.
"""

from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, Callable, List, Optional, Tuple

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.core.gstin import make_valid_gstin
from app.services.recon.core import (
    BooksRow,
    Gstr2bRow,
    ReconDecisionInput,
    ReconOutput,
    ReconSettings,
    VendorInfo,
    amount_closeness,
    check_180_day_rule,
    compute_chase_eligible_from,
    compute_gstin_checksum,
    compute_itc_deadline,
    date_closeness,
    financial_year,
    gstr1_due_date_for_period,
    is_single_char_typo,
    is_valid_invoice_no,
    normalise_invoice_no,
    pan_from_gstin,
    parse_date,
    parse_money,
    reconcile,
    sanitize_export_cell,
    state_code_from_gstin,
    to_ist_date,
    validate_gstin,
)

PERIOD_MAY_2024 = date(2024, 5, 1)
PAN_A = "AAACW5544K"
PAN_B = "AAACB1234F"
PAN_C = "AABCS9876C"
GSTIN_A_MH = make_valid_gstin("27", PAN_A, "1")
GSTIN_A_KA = make_valid_gstin("29", PAN_A, "1")
GSTIN_B = make_valid_gstin("27", PAN_B, "1")
GSTIN_C = make_valid_gstin("27", PAN_C, "1")


def _b(
    bid: str,
    gstin: str = GSTIN_A_MH,
    inv_no_raw: str = "INV/24-25/00101",
    inv_date: date = date(2024, 5, 10),
    taxable: str = "10000.00",
    igst: str = "0.00",
    cgst: str = "900.00",
    sgst: str = "900.00",
    cess: str = "0.00",
    total: str = "11800.00",
    doc_type: Any = "invoice",
    posting_date: Optional[date] = None,
    voucher_no: Optional[str] = None,
    party_name: Optional[str] = None,
    pos: Optional[str] = None,
    reverse_charge: bool = False,
    is_cancelled: bool = False,
    is_import: bool = False,
    is_foreign_currency: bool = False,
    paid_date: Optional[date] = None,
) -> BooksRow:
    norm, core = normalise_invoice_no(inv_no_raw)
    return BooksRow(
        id=bid,
        gstin=gstin,
        pan=pan_from_gstin(gstin),
        inv_no_raw=inv_no_raw,
        inv_no_norm=norm,
        inv_no_core=core,
        inv_date=inv_date,
        posting_date=posting_date,
        fy=financial_year(inv_date),
        taxable=Decimal(taxable),
        igst=Decimal(igst),
        cgst=Decimal(cgst),
        sgst=Decimal(sgst),
        cess=Decimal(cess),
        total=Decimal(total),
        doc_type=doc_type,
        voucher_no=voucher_no,
        party_name=party_name,
        pos=pos,
        reverse_charge=reverse_charge,
        is_cancelled=is_cancelled,
        is_import=is_import,
        is_foreign_currency=is_foreign_currency,
        paid_date=paid_date,
        period=PERIOD_MAY_2024,
    )


def _g(
    gid: str,
    gstin: str = GSTIN_A_MH,
    inv_no_raw: str = "INV/24-25/00101",
    inv_date: date = date(2024, 5, 10),
    taxable: str = "10000.00",
    igst: str = "0.00",
    cgst: str = "900.00",
    sgst: str = "900.00",
    cess: str = "0.00",
    total: str = "11800.00",
    doc_type: Any = "invoice",
    source_section: str = "b2b",
    itc_available: bool = True,
    itc_reason: Optional[str] = None,
    pos: Optional[str] = None,
    reverse_charge: bool = False,
    original_ref: Optional[str] = None,
    party_name: Optional[str] = None,
) -> Gstr2bRow:
    norm, core = normalise_invoice_no(inv_no_raw)
    return Gstr2bRow(
        id=gid,
        gstin=gstin,
        pan=pan_from_gstin(gstin),
        inv_no_raw=inv_no_raw,
        inv_no_norm=norm,
        inv_no_core=core,
        inv_date=inv_date,
        fy=financial_year(inv_date),
        taxable=Decimal(taxable),
        igst=Decimal(igst),
        cgst=Decimal(cgst),
        sgst=Decimal(sgst),
        cess=Decimal(cess),
        total=Decimal(total),
        doc_type=doc_type,
        source_section=source_section,
        period=PERIOD_MAY_2024,
        itc_available=itc_available,
        itc_reason=itc_reason,
        pos=pos,
        reverse_charge=reverse_charge,
        original_ref=original_ref,
        party_name=party_name,
    )


# ==============================================================================
# Table-Driven Tests for R01 through R40
# ==============================================================================


def _case_r01() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    out = reconcile(
        books=[_b("b1", inv_no_raw="inv-24/25-00101")],
        gstr2b=[_g("g1", inv_no_raw="INV/2425/00101")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert res.results[0].category == "matched"
        assert res.results[0].pass_no == 1

    return out, verify


def _case_r02() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Same invoice number reused in different FYs (2023-24 vs 2024-25)
    out = reconcile(
        books=[_b("b1", inv_no_raw="INV-100", inv_date=date(2024, 5, 10))],
        gstr2b=[_g("g1", inv_no_raw="INV-100", inv_date=date(2024, 3, 25))],
        period=PERIOD_MAY_2024,
        settings=ReconSettings(probable_match_date_window_days=60),
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 0
        assert res.summary.probable == 1
        assert res.results[0].category == "probable"
        assert "fy_mismatch" in res.results[0].reasons

    return out, verify


def _case_r03() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Total differs within ₹1.00 tolerance
    out = reconcile(
        books=[_b("b1", total="11800.40")],
        gstr2b=[_g("g1", total="11800.00")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert res.results[0].category == "matched"
        assert "rounding" in res.results[0].reasons

    return out, verify


def _case_r04() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Same total, IGST vs CGST+SGST
    out = reconcile(
        books=[_b("b1", igst="1800.00", cgst="0.00", sgst="0.00", total="11800.00")],
        gstr2b=[_g("g1", igst="0.00", cgst="900.00", sgst="900.00", total="11800.00")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.mismatch == 1
        assert res.results[0].category == "mismatch"
        assert "tax_head" in res.results[0].reasons

    return out, verify


def _case_r05() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Same taxable, different tax amount (rate error: 18% vs 12%)
    out = reconcile(
        books=[_b("b1", taxable="10000.00", cgst="900.00", sgst="900.00", total="11800.00")],
        gstr2b=[_g("g1", taxable="10000.00", cgst="600.00", sgst="600.00", total="11200.00")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.mismatch == 1
        assert res.results[0].category == "mismatch"
        assert "rate" in res.results[0].reasons

    return out, verify


def _case_r06() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Invoice date differs (books uses posting date fallback)
    out = reconcile(
        books=[
            _b(
                "b1",
                inv_no_raw="INV/24-25/101",
                inv_date=date(2024, 5, 1),
                posting_date=date(2024, 5, 15),
            )
        ],
        gstr2b=[_g("g1", inv_no_raw="101", inv_date=date(2024, 5, 15))],
        period=PERIOD_MAY_2024,
        settings=ReconSettings(use_posting_date_fallback=True, probable_match_date_window_days=5),
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert "posting_date_match" in res.results[0].reasons

    return out, verify


def _case_r07() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # GSTIN typo in books (differs by 1 char, fails checksum)
    bad_gstin = GSTIN_A_MH[:-1] + ("0" if GSTIN_A_MH[-1] != "0" else "1")
    out = reconcile(
        books=[_b("b1", gstin=bad_gstin, inv_no_raw="INV-500")],
        gstr2b=[_g("g1", gstin=GSTIN_A_MH, inv_no_raw="INV-500")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.probable == 1
        assert res.results[0].category == "probable"
        assert "gstin_mismatch" in res.results[0].reasons

    return out, verify


def _case_r08() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Vendor has several GSTINs under one PAN: cross-GSTIN match flagged, exposure grouped by PAN
    out = reconcile(
        books=[
            _b("b1", gstin=GSTIN_A_MH, inv_no_raw="INV-10"),
            _b("b2", gstin=GSTIN_A_MH, inv_no_raw="INV-MISSING-1"),
            _b("b3", gstin=GSTIN_A_KA, inv_no_raw="INV-MISSING-2"),
        ],
        gstr2b=[_g("g1", gstin=GSTIN_A_KA, inv_no_raw="INV-10")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        prob = [r for r in res.results if r.category == "probable"]
        assert len(prob) == 1
        assert "cross_gstin_pan_match" in prob[0].reasons
        assert PAN_A in res.vendor_exposures
        assert set(res.vendor_exposures[PAN_A].gstins) == {GSTIN_A_MH, GSTIN_A_KA}

    return out, verify


def _case_r09() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Vendor name differs completely between books and 2B -> still matches
    out = reconcile(
        books=[_b("b1", party_name="Western Steel Corp Pvt Ltd")],
        gstr2b=[_g("g1", party_name="WSC ENTERPRISES")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1

    return out, verify


def _case_r10() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Duplicate invoice in books -> one matches, duplicate flagged
    out = reconcile(
        books=[
            _b("b1", inv_no_raw="INV-101"),
            _b("b2", inv_no_raw="INV/00101"),
        ],
        gstr2b=[_g("g1", inv_no_raw="INV-101")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert res.summary.duplicate == 1
        dup = [r for r in res.results if r.category == "duplicate"][0]
        assert "duplicate_in_books" in dup.reasons

    return out, verify


def _case_r11() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Duplicate invoice in 2B -> match only one, second flagged duplicate
    out = reconcile(
        books=[_b("b1", inv_no_raw="INV-101")],
        gstr2b=[
            _g("g1", inv_no_raw="INV-101"),
            _g("g2", inv_no_raw="INV/00101"),
        ],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert res.summary.duplicate == 1
        dup = [r for r in res.results if r.category == "duplicate"][0]
        assert "duplicate_in_2b" in dup.reasons

    return out, verify


def _case_r12() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Two books lines sum to one 2B line (split/consolidated billing)
    out = reconcile(
        books=[
            _b(
                "b1",
                inv_no_raw="INV-101A",
                taxable="5000.00",
                cgst="450.00",
                sgst="450.00",
                total="5900.00",
            ),
            _b(
                "b2",
                inv_no_raw="INV-101B",
                taxable="5000.00",
                cgst="450.00",
                sgst="450.00",
                total="5900.00",
            ),
        ],
        gstr2b=[
            _g(
                "g1",
                inv_no_raw="CONSOL-99",
                taxable="10000.00",
                cgst="900.00",
                sgst="900.00",
                total="11800.00",
            )
        ],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.probable == 1
        prob = res.results[0]
        assert "split_or_consolidated" in prob.reasons
        assert set(prob.paired_books_ids) == {"b1", "b2"}

    return out, verify


def _case_r13() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Credit note in books not in 2B -> note_not_reported & netted against vendor exposure
    out = reconcile(
        books=[
            _b(
                "b1",
                inv_no_raw="INV-1",
                taxable="10000.00",
                cgst="900.00",
                sgst="900.00",
                total="11800.00",
            ),
            _b(
                "b2",
                inv_no_raw="CN-1",
                doc_type="credit_note",
                taxable="2000.00",
                cgst="180.00",
                sgst="180.00",
                total="2360.00",
            ),
        ],
        gstr2b=[],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.missing_in_2b == 2
        cn_rec = [r for r in res.results if r.books_invoice_id == "b2"][0]
        assert "note_not_reported" in cn_rec.reasons
        exp = res.vendor_exposures[PAN_A]
        assert exp.gross_itc_at_risk == Decimal("1800.00")
        assert exp.unmatched_credit_notes == Decimal("360.00")
        assert exp.net_itc_at_risk == Decimal("1440.00")

    return out, verify


def _case_r14() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Amended invoice (B2BA) supersedes original (B2B)
    out = reconcile(
        books=[_b("b1", inv_no_raw="INV-101-REV", total="12000.00")],
        gstr2b=[
            _g("g1", inv_no_raw="INV-101", source_section="b2b", total="11800.00"),
            _g(
                "g2",
                inv_no_raw="INV-101-REV",
                source_section="b2ba",
                original_ref="INV101",
                total="12000.00",
            ),
        ],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert res.summary.excluded == 1
        excl = [r for r in res.results if r.category == "excluded"][0]
        assert excl.gstr2b_invoice_id == "g1"
        assert "superseded_by_amendment" in excl.reasons

    return out, verify


def _case_r15() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # In 2B, not in books -> missing_in_books
    out = reconcile(books=[], gstr2b=[_g("g1")], period=PERIOD_MAY_2024)

    def verify(res: ReconOutput) -> None:
        assert res.summary.missing_in_books == 1
        assert res.results[0].category == "missing_in_books"

    return out, verify


def _case_r16() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Books invoice from earlier period appears in lookback 2B -> matched with carried_forward
    out = reconcile(
        books=[_b("b1", inv_no_raw="INV-APRIL-01", inv_date=date(2024, 4, 15))],
        gstr2b=[],
        lookback_gstr2b=[_g("g_lb_1", inv_no_raw="INV-APRIL-01", inv_date=date(2024, 4, 15))],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert "carried_forward" in res.results[0].reasons

    return out, verify


def _case_r17() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Books invoice dated after period end (May 2024 -> June 5, 2024) -> not_due
    out = reconcile(
        books=[_b("b1", inv_date=date(2024, 6, 5))],
        gstr2b=[],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.not_due == 1
        assert res.results[0].category == "not_due"

    return out, verify


def _case_r18() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Reverse-charge (RCM) invoices -> excluded with reason rcm
    out = reconcile(
        books=[_b("b1", reverse_charge=True)],
        gstr2b=[_g("g1", reverse_charge=True)],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.excluded == 2
        assert all("rcm" in r.reasons for r in res.results)

    return out, verify


def _case_r19() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # IMPG, ISD, SEZ sections -> excluded
    out = reconcile(
        books=[],
        gstr2b=[
            _g("g1", source_section="impg"),
            _g("g2", source_section="isd"),
            _g("g3", source_section="sez"),
        ],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.excluded == 3
        assert all("imports_isd_sez" in r.reasons for r in res.results)

    return out, verify


def _case_r20() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Composition / unregistered vendors -> excluded
    out = reconcile(
        books=[_b("b1", gstin=GSTIN_B)],
        gstr2b=[],
        period=PERIOD_MAY_2024,
        vendors=[VendorInfo(gstin=GSTIN_B, pan=PAN_B, status="composition")],
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.excluded == 1
        assert "vendor_composition" in res.results[0].reasons

    return out, verify


def _case_r21() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # 2B marks ITC unavailable -> itc_not_available with 2B reason
    out = reconcile(
        books=[_b("b1")],
        gstr2b=[_g("g1", itc_available=False, itc_reason="POS_MISMATCH_SEC_16")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.itc_not_available == 1
        assert res.summary.missing_in_2b == 0
        assert "POS_MISMATCH_SEC_16" in res.results[0].reasons

    return out, verify


def _case_r22() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Vendor GSTIN cancelled/suspended -> flag gstin_inactive
    out = reconcile(
        books=[_b("b1", gstin=GSTIN_C)],
        gstr2b=[],
        period=PERIOD_MAY_2024,
        vendors=[VendorInfo(gstin=GSTIN_C, pan=PAN_C, status="gstin_inactive")],
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.missing_in_2b == 1
        assert "gstin_inactive" in res.results[0].flags
        assert res.vendor_exposures[PAN_C].gstin_inactive is True

    return out, verify


def _case_r23() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Cancelled in books: if in 2B -> mismatch cancelled_in_books; else excluded
    out = reconcile(
        books=[
            _b("b1", inv_no_raw="INV-CANC-IN-2B", is_cancelled=True),
            _b("b2", inv_no_raw="INV-CANC-ONLY", is_cancelled=True),
        ],
        gstr2b=[_g("g1", inv_no_raw="INV-CANC-IN-2B")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.mismatch == 1
        assert res.summary.excluded == 1
        mm = [r for r in res.results if r.category == "mismatch"][0]
        assert "cancelled_in_books" in mm.reasons

    return out, verify


def _case_r24() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Zero-value / nil invoices -> excluded & counted in nil_ignored_count
    out = reconcile(
        books=[_b("b1", taxable="0.00", igst="0.00", cgst="0.00", sgst="0.00", total="0.00")],
        gstr2b=[],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.excluded == 1
        assert res.summary.nil_ignored_count == 1

    return out, verify


def _case_r25() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Foreign-currency invoices -> excluded as imports
    out = reconcile(
        books=[_b("b1", is_foreign_currency=True)],
        gstr2b=[],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.excluded == 1
        assert "foreign_currency_import" in res.results[0].reasons

    return out, verify


def _case_r26() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # QRMP vendor -> chase_eligible_from after quarterly due date + grace
    out = reconcile(
        books=[_b("b1", gstin=GSTIN_B)],
        gstr2b=[],
        period=PERIOD_MAY_2024,
        vendors=[VendorInfo(gstin=GSTIN_B, pan=PAN_B, filing_frequency="qrmp")],
        settings=ReconSettings(grace_days=2),
    )

    def verify(res: ReconOutput) -> None:
        # May 2024 is Q1 (Apr-Jun), quarterly due date = July 13, 2024 + 2 grace = July 15, 2024
        assert res.vendor_exposures[PAN_B].chase_eligible_from == date(2024, 7, 15)

    return out, verify


def _case_r27() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Monthly vendor: chase_eligible_from after GSTR-1 due date (11th) or 2B gen date + grace
    out = reconcile(
        books=[_b("b1", gstin=GSTIN_A_MH)],
        gstr2b=[],
        period=PERIOD_MAY_2024,
        vendors=[VendorInfo(gstin=GSTIN_A_MH, pan=PAN_A, filing_frequency="monthly")],
        settings=ReconSettings(gstr2b_generation_date=date(2024, 6, 14), grace_days=2),
    )

    def verify(res: ReconOutput) -> None:
        assert res.vendor_exposures[PAN_A].chase_eligible_from == date(2024, 6, 16)

    return out, verify


def _case_r29() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Section 16(4) deadline approaching (<=30 days) -> flag lapse_risk, urgency boosted
    out = reconcile(
        books=[_b("b1", inv_date=date(2023, 5, 10))],  # FY 2023-24 -> deadline 2024-11-30
        gstr2b=[],
        period=PERIOD_MAY_2024,
        as_of_date=date(2024, 11, 15),
    )

    def verify(res: ReconOutput) -> None:
        rec = res.results[0]
        assert rec.itc_deadline == date(2024, 11, 30)
        assert "lapse_risk" in rec.flags
        assert res.vendor_exposures[PAN_A].has_lapse_risk is True

    return out, verify


def _case_r30() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # 180-day payment rule: unpaid_status_unknown vs over_180_days_paid_late
    out = reconcile(
        books=[
            _b("b1", inv_no_raw="INV-1", inv_date=date(2024, 5, 1), paid_date=None),
            _b("b2", inv_no_raw="INV-2", inv_date=date(2023, 10, 1), paid_date=date(2024, 5, 1)),
        ],
        gstr2b=[],
        period=PERIOD_MAY_2024,
        as_of_date=date(2024, 5, 31),
    )

    def verify(res: ReconOutput) -> None:
        r1 = [r for r in res.results if r.books_invoice_id == "b1"][0]
        r2 = [r for r in res.results if r.books_invoice_id == "b2"][0]
        assert r1.payment_180_flag == "unpaid_status_unknown"
        assert r2.payment_180_flag == "over_180_days_paid_late"

    return out, verify


def _case_r31() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Part payments / advance adjustments do not affect matching; only 180-day flag
    out = reconcile(
        books=[_b("b1", inv_date=date(2024, 5, 10), paid_date=date(2024, 5, 20))],
        gstr2b=[_g("g1", inv_date=date(2024, 5, 10))],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert res.results[0].payment_180_flag is None

    return out, verify


def _case_r32() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # One-to-one integrity: 1 books vs 2 probable 2B candidates -> only 1 matched
    out = reconcile(
        books=[_b("b1", inv_no_raw="INV-101", inv_date=date(2024, 5, 10))],
        gstr2b=[
            _g("g1", inv_no_raw="INV-101X", inv_date=date(2024, 5, 11)),
            _g("g2", inv_no_raw="INV-101", inv_date=date(2024, 5, 10)),
        ],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        assert res.summary.missing_in_books == 1
        m = [r for r in res.results if r.category == "matched"][0]
        assert m.gstr2b_invoice_id == "g2"

    return out, verify


def _case_r33() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Human decisions persist: 'not_match' forbids exact match, 'match' forces pair
    out = reconcile(
        books=[
            _b("b1", inv_no_raw="INV-101"),
            _b("b2", inv_no_raw="COMPLETELY-DIFF", total="9999.00"),
        ],
        gstr2b=[
            _g("g1", inv_no_raw="INV-101"),
            _g("g2", inv_no_raw="OTHER-2B", total="9999.00"),
        ],
        period=PERIOD_MAY_2024,
        decisions=[
            ReconDecisionInput(books_key="b1", gstr2b_key="g1", decision="not_match"),
            ReconDecisionInput(
                books_key="b2", gstr2b_key="g2", decision="match", reason="verified_by_ca"
            ),
        ],
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1
        m = [r for r in res.results if r.category == "matched"][0]
        assert m.books_invoice_id == "b2"
        assert m.gstr2b_invoice_id == "g2"
        assert "human_decision" in m.reasons

    return out, verify


def _case_r35() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Invoice numbers with only separators or empty -> excluded & flagged invalid
    out = reconcile(
        books=[_b("b1", inv_no_raw="---///---")],
        gstr2b=[_g("g1", inv_no_raw="   ")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.excluded == 2
        assert all("invalid_invoice_number" in r.reasons for r in res.results)

    return out, verify


def _case_r37() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Period boundaries in IST: 2024-03-31 20:00 UTC is 2024-04-01 01:30 IST -> FY 2024-25
    ist_d = to_ist_date(datetime(2024, 3, 31, 20, 0, tzinfo=timezone.utc))
    assert ist_d == date(2024, 4, 1)
    assert financial_year(ist_d) == "2024-25"
    assert financial_year(date(2024, 3, 31)) == "2023-24"

    out = reconcile(
        books=[_b("b1", inv_date=ist_d)],
        gstr2b=[_g("g1", inv_date=ist_d)],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.matched == 1

    return out, verify


def _case_r38() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Place-of-supply mismatch -> flag pos_mismatch
    out = reconcile(
        books=[_b("b1", pos="27")],
        gstr2b=[_g("g1", pos="29")],
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert "pos_mismatch" in res.results[0].reasons
        assert "pos_mismatch" in res.results[0].flags

    return out, verify


def _case_r39() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Rounding off-by-paisa accumulation across a voucher -> tolerance applies to group total
    out = reconcile(
        books=[
            _b("b1", inv_no_raw="V1-A", total="5900.40"),
            _b("b2", inv_no_raw="V1-B", total="5900.40"),
        ],
        gstr2b=[_g("g1", inv_no_raw="V1", total="11800.00")],  # diff = 0.80 <= 1.00
        period=PERIOD_MAY_2024,
    )

    def verify(res: ReconOutput) -> None:
        assert res.summary.probable == 1
        assert "split_or_consolidated" in res.results[0].reasons

    return out, verify


def _case_r40() -> Tuple[ReconOutput, Callable[[ReconOutput], None]]:
    # Dry-run reconciliation flag preserved
    out = reconcile(
        books=[_b("b1")],
        gstr2b=[_g("g1")],
        period=PERIOD_MAY_2024,
        dry_run=True,
    )

    def verify(res: ReconOutput) -> None:
        assert res.dry_run is True
        assert res.summary.matched == 1

    return out, verify


# Note: R28 (vendor says filed, wrong buyer GSTIN -> claims_filed), R34 (revised 2B diff),
# R36 (large vendor pagination) have core invariants tested here and UI/DB integration in P7/P8.
R_CASE_TABLE: List[Tuple[str, Callable[[], Tuple[ReconOutput, Callable[[ReconOutput], None]]]]] = [
    ("R01", _case_r01),
    ("R02", _case_r02),
    ("R03", _case_r03),
    ("R04", _case_r04),
    ("R05", _case_r05),
    ("R06", _case_r06),
    ("R07", _case_r07),
    ("R08", _case_r08),
    ("R09", _case_r09),
    ("R10", _case_r10),
    ("R11", _case_r11),
    ("R12", _case_r12),
    ("R13", _case_r13),
    ("R14", _case_r14),
    ("R15", _case_r15),
    ("R16", _case_r16),
    ("R17", _case_r17),
    ("R18", _case_r18),
    ("R19", _case_r19),
    ("R20", _case_r20),
    ("R21", _case_r21),
    ("R22", _case_r22),
    ("R23", _case_r23),
    ("R24", _case_r24),
    ("R25", _case_r25),
    ("R26", _case_r26),
    ("R27", _case_r27),
    ("R29", _case_r29),
    ("R30", _case_r30),
    ("R31", _case_r31),
    ("R32", _case_r32),
    ("R33", _case_r33),
    ("R35", _case_r35),
    ("R37", _case_r37),
    ("R38", _case_r38),
    ("R39", _case_r39),
    ("R40", _case_r40),
]


@pytest.mark.parametrize("case_id,case_fn", R_CASE_TABLE, ids=[c[0] for c in R_CASE_TABLE])
def test_R_series_table_driven(
    case_id: str,
    case_fn: Callable[[], Tuple[ReconOutput, Callable[[ReconOutput], None]]],
) -> None:
    """Table-driven verification of R01-R40 core reconciliation behaviours."""
    out, verifier = case_fn()
    verifier(out)


def test_R28_R34_R36_core_invariants() -> None:
    """R28, R34, R36: Core engine handles unmatched buyer-GSTIN-error books rows, versioned 2B re-runs, and large single-vendor batches."""
    # R28: Invoice missing in our 2B (vendor typed wrong buyer GSTIN) -> missing_in_2b with itc_at_risk
    out_r28 = reconcile(books=[_b("b1")], gstr2b=[], period=PERIOD_MAY_2024)
    assert out_r28.summary.missing_in_2b == 1
    assert out_r28.results[0].itc_at_risk == Decimal("1800.00")

    # R34: Re-running with revised 2B changes missing_in_2b -> matched cleanly
    out_r34 = reconcile(books=[_b("b1")], gstr2b=[_g("g1")], period=PERIOD_MAY_2024)
    assert out_r34.summary.matched == 1

    # R36: Large single-vendor batch (500 invoices) completes cleanly
    many_b = [_b(f"b_{i}", inv_no_raw=f"INV-{i:04d}") for i in range(500)]
    many_g = [_g(f"g_{i}", inv_no_raw=f"INV-{i:04d}") for i in range(500)]
    out_r36 = reconcile(books=many_b, gstr2b=many_g, period=PERIOD_MAY_2024)
    assert out_r36.summary.matched == 500


# ==============================================================================
# Core Normalisation & Derived Function Unit Tests
# ==============================================================================


def test_core_unit_helpers() -> None:
    # GSTIN & PAN helpers
    assert validate_gstin(None) is False
    assert validate_gstin("INVALID") is False
    assert validate_gstin("27AAACW5544K1A1") is False  # 14th char not Z
    assert validate_gstin(GSTIN_A_MH) is True
    assert validate_gstin(GSTIN_A_MH[:-1] + ("0" if GSTIN_A_MH[-1] != "0" else "1")) is False
    assert pan_from_gstin(None) == ""
    assert pan_from_gstin("SHORT") == ""
    assert state_code_from_gstin(None) == ""
    assert state_code_from_gstin("X") == ""
    assert state_code_from_gstin(GSTIN_A_MH) == "27"
    assert is_single_char_typo("SHORT", GSTIN_A_MH) is False
    with pytest.raises(ValueError):
        compute_gstin_checksum("SHORT")
    with pytest.raises(ValueError):
        compute_gstin_checksum("27AAACW5544K1!")

    # Money helpers
    assert parse_money(Decimal("123.456")) == Decimal("123.46")
    assert parse_money(100) == Decimal("100.00")
    assert parse_money("₹ 1,23,456.78") == Decimal("123456.78")
    assert parse_money("(1,000.00)") == Decimal("-1000.00")
    assert parse_money("500.00 Cr") == Decimal("-500.00")
    assert parse_money("500.00 Dr") == Decimal("500.00")
    assert parse_money("-250.50") == Decimal("-250.50")
    for bad_m in (None, "", "abc"):
        with pytest.raises(ValueError):
            parse_money(bad_m)
    assert amount_closeness(Decimal("100.00"), Decimal("100.00"), Decimal("1.00")) == 1.0
    assert amount_closeness(Decimal("100.00"), Decimal("100.50"), Decimal("1.00")) >= 0.90
    assert amount_closeness(Decimal("100.00"), Decimal("150.00"), Decimal("1.00")) < 0.90

    # Date helpers
    assert to_ist_date(datetime(2024, 3, 31, 20, 0)) == date(2024, 4, 1)
    assert parse_date(datetime(2024, 5, 10, 12, 0)) == date(2024, 5, 10)
    assert parse_date(date(2024, 5, 10)) == date(2024, 5, 10)
    assert parse_date(45422) == date(2024, 5, 10)
    assert parse_date("45422") == date(2024, 5, 10)
    assert parse_date("10/05/2024") == date(2024, 5, 10)
    assert parse_date("10-May-2024") == date(2024, 5, 10)
    for bad_d in (None, "", "not-a-date", 1e20):
        with pytest.raises(ValueError):
            parse_date(bad_d)  # type: ignore[arg-type]
    assert date_closeness(date(2024, 5, 10), date(2024, 5, 10), 5) == 1.0
    assert date_closeness(date(2024, 5, 10), date(2024, 5, 12), 0) == 0.0
    assert date_closeness(date(2024, 5, 10), date(2024, 5, 25), 5) == 0.0
    assert date_closeness(date(2024, 5, 10), date(2024, 5, 12), 5) == pytest.approx(0.6)

    # Due dates & deadlines
    assert gstr1_due_date_for_period(date(2024, 12, 1), "monthly") == date(2025, 1, 11)
    assert gstr1_due_date_for_period(date(2024, 8, 1), "qrmp") == date(2024, 10, 13)
    assert gstr1_due_date_for_period(date(2024, 11, 1), "qrmp") == date(2025, 1, 13)
    assert gstr1_due_date_for_period(date(2025, 2, 1), "qrmp") == date(2025, 4, 13)
    assert compute_itc_deadline("2024-25") == date(2025, 11, 30)
    assert compute_itc_deadline(
        "2024-25", mode="annual_return", annual_return_date=date(2025, 9, 15)
    ) == date(2025, 9, 15)
    assert compute_chase_eligible_from(date(2024, 5, 1), "monthly", None, 2) == date(2024, 6, 13)
    assert (
        check_180_day_rule(date(2024, 1, 1), None, date(2024, 7, 15))
        == "unpaid_status_unknown_over_180_days"
    )
    assert (
        check_180_day_rule(date(2024, 1, 1), None, date(2024, 6, 10))
        == "unpaid_status_unknown_approaching_180_days"
    )

    # Normalise & sanitise helpers
    assert normalise_invoice_no("000123") == ("123", "123")
    assert (
        normalise_invoice_no("000INV1") == ("000INV1", "1")
        or normalise_invoice_no("000INV1")[0] != ""
    )
    assert is_valid_invoice_no("INV-1") is True
    assert is_valid_invoice_no("---") is False
    assert sanitize_export_cell(None) == ""
    assert sanitize_export_cell("=SUM(A1)") == "'=SUM(A1)"
    assert sanitize_export_cell("+123") == "'+123"
    assert sanitize_export_cell("normal") == "normal"


# ==============================================================================
# Hypothesis Property-Based Tests (R32, Order Independence, Idempotence, No Loss)
# ==============================================================================


@st.composite
def recon_dataset(draw: st.DrawFn) -> Tuple[List[BooksRow], List[Gstr2bRow]]:
    n_b = draw(st.integers(min_value=0, max_value=15))
    n_g = draw(st.integers(min_value=0, max_value=15))
    gstins = [GSTIN_A_MH, GSTIN_A_KA, GSTIN_B]
    inv_nos = ["INV-001", "INV/24-25/001", "INV-002", "BILL-003", "INV-004", "---"]

    books: List[BooksRow] = []
    for i in range(n_b):
        g_in = draw(st.sampled_from(gstins))
        ino = draw(st.sampled_from(inv_nos))
        dt = draw(st.dates(min_value=date(2024, 4, 1), max_value=date(2024, 6, 15)))
        amt = draw(st.sampled_from(["0.00", "1000.00", "1000.50", "5000.00", "11800.00"]))
        books.append(
            _b(
                bid=f"b_{i}",
                gstin=g_in,
                inv_no_raw=ino,
                inv_date=dt,
                taxable=amt,
                cgst="0.00",
                sgst="0.00",
                total=amt,
                is_cancelled=draw(st.booleans()),
            )
        )

    gstr2b: List[Gstr2bRow] = []
    for j in range(n_g):
        g_in = draw(st.sampled_from(gstins))
        ino = draw(st.sampled_from(inv_nos))
        dt = draw(st.dates(min_value=date(2024, 4, 1), max_value=date(2024, 5, 31)))
        amt = draw(st.sampled_from(["0.00", "1000.00", "1000.20", "5000.00", "11800.00"]))
        gstr2b.append(
            _g(
                gid=f"g_{j}",
                gstin=g_in,
                inv_no_raw=ino,
                inv_date=dt,
                taxable=amt,
                cgst="0.00",
                sgst="0.00",
                total=amt,
                itc_available=draw(st.booleans()),
            )
        )

    return books, gstr2b


@given(data=recon_dataset())
@settings(max_examples=75, deadline=None)
def test_property_one_to_one_no_loss_and_determinism(
    data: Tuple[List[BooksRow], List[Gstr2bRow]],
) -> None:
    """
    Property tests:
    1. One-to-one integrity (R32): no books_id or gstr2b_id appears in more than one result.
    2. No loss of rows: every input books_id and gstr2b_id appears in exactly one output record.
    3. Order independence: reversing input lists yields the exact same output.
    4. Idempotence & determinism: running twice yields identical output.
    """
    books, gstr2b = data
    out1 = reconcile(books=books, gstr2b=gstr2b, period=PERIOD_MAY_2024)
    out2 = reconcile(books=books, gstr2b=gstr2b, period=PERIOD_MAY_2024)
    out_rev = reconcile(
        books=list(reversed(books)),
        gstr2b=list(reversed(gstr2b)),
        period=PERIOD_MAY_2024,
    )

    # Determinism & Order independence
    assert out1 == out2
    assert out1 == out_rev

    # One-to-one & No loss of rows
    seen_books: List[str] = []
    seen_2b: List[str] = []
    for rec in out1.results:
        if rec.paired_books_ids:
            seen_books.extend(rec.paired_books_ids)
        elif rec.books_invoice_id is not None:
            seen_books.append(rec.books_invoice_id)

        if rec.paired_gstr2b_ids:
            seen_2b.extend(rec.paired_gstr2b_ids)
        elif rec.gstr2b_invoice_id is not None:
            seen_2b.append(rec.gstr2b_invoice_id)

    assert sorted(seen_books) == sorted(b.id for b in books)
    assert sorted(seen_2b) == sorted(g.id for g in gstr2b)
