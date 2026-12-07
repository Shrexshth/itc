"""
Pure pre-filtering, tagging, deduplication, and amendment superseding logic.
Covers R10, R11, R14, R17-R25, R33, R35.
Zero I/O imports. Strictly typed.
"""

from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Dict, List, Set, Tuple

from app.services.recon.core.money import ZERO_MONEY
from app.services.recon.core.types import (
    BooksRow,
    Gstr2bRow,
    ReconDecisionInput,
    ReconResultRecord,
    VendorInfo,
)


def _period_end(period: date) -> date:
    last_day = monthrange(period.year, period.month)[1]
    return date(period.year, period.month, last_day)


def _is_nil_row(
    taxable: Decimal,
    igst: Decimal,
    cgst: Decimal,
    sgst: Decimal,
    cess: Decimal,
    total: Decimal,
) -> bool:
    return (
        taxable == ZERO_MONEY
        and igst == ZERO_MONEY
        and cgst == ZERO_MONEY
        and sgst == ZERO_MONEY
        and cess == ZERO_MONEY
        and total == ZERO_MONEY
    )


@dataclass
class PrefilterOutcome:
    active_books: List[BooksRow]
    cancelled_books: List[BooksRow]
    active_gstr2b: List[Gstr2bRow]
    prefilter_results: List[ReconResultRecord]
    nil_ignored_count: int


def prefilter_rows(
    books: List[BooksRow],
    gstr2b: List[Gstr2bRow],
    period: date,
    vendors_by_gstin: Dict[str, VendorInfo],
    decisions: List[ReconDecisionInput],
) -> PrefilterOutcome:
    """
    Runs deterministic pre-filtering and tagging on Books and GSTR-2B rows before matching.
    Every excluded/duplicate/not_due row produces a ReconResultRecord so no row is lost.
    """
    period_end_dt = _period_end(period)
    results: List[ReconResultRecord] = []
    nil_count = 0

    # Decision tags
    decided_duplicate_books: Set[str] = {
        d.books_key for d in decisions if d.decision == "duplicate" and d.books_key
    }
    decided_cancelled_books: Set[str] = {
        d.books_key for d in decisions if d.decision == "cancelled" and d.books_key
    }
    decided_duplicate_2b: Set[str] = {
        d.gstr2b_key for d in decisions if d.decision == "duplicate" and d.gstr2b_key
    }

    # Sort inputs deterministically by id so duplicate/amendment resolution is order-independent
    sorted_books = sorted(books, key=lambda r: (r.inv_date, r.gstin, r.inv_no_norm, r.id))
    sorted_2b = sorted(gstr2b, key=lambda r: (r.inv_date, r.gstin, r.inv_no_norm, r.id))

    # ------------------------------------------------------------------
    # 1. GSTR-2B Pre-filtering (R14 amendments, R19 IMPG/ISD/SEZ, R24 nil, R35 invalid, R11 duplicates)
    # ------------------------------------------------------------------
    # R14: Identify originals superseded by B2BA / CDNRA amendments
    superseded_keys: Dict[Tuple[str, str], str] = {}
    for row in sorted_2b:
        if row.source_section.lower() in ("b2ba", "cdnra") and row.original_ref:
            superseded_keys[(row.gstin.upper(), row.original_ref.strip().upper())] = row.id

    active_2b: List[Gstr2bRow] = []
    seen_2b_keys: Set[Tuple[str, str, str, str]] = set()
    seen_2b_core_keys: Set[Tuple[str, str, str, str, Decimal]] = set()

    for row in sorted_2b:
        if row.id in decided_duplicate_2b:
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=row.id,
                    category="duplicate",
                    reasons=("duplicate_in_2b", "human_decision"),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R35: empty or separator-only invoice number
        if not row.inv_no_norm:
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=row.id,
                    category="excluded",
                    reasons=("invalid_invoice_number",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R24: Zero-value / nil invoice
        if _is_nil_row(row.taxable, row.igst, row.cgst, row.sgst, row.cess, row.total):
            nil_count += 1
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=row.id,
                    category="excluded",
                    reasons=("nil_invoice",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R14: Superseded original in B2B / CDNR
        sec = row.source_section.lower()
        if sec in ("b2b", "cdnr"):
            amend_id = superseded_keys.get(
                (row.gstin.upper(), row.inv_no_norm.upper())
            ) or superseded_keys.get((row.gstin.upper(), row.inv_no_raw.strip().upper()))
            if amend_id:
                results.append(
                    ReconResultRecord(
                        books_invoice_id=None,
                        gstr2b_invoice_id=row.id,
                        category="excluded",
                        reasons=("superseded_by_amendment",),
                        score=ZERO_MONEY,
                        pass_no=0,
                        diff={"superseded_by": amend_id},
                    )
                )
                continue

        # R19: IMPG, ISD, SEZ
        if sec in ("impg", "isd", "sez"):
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=row.id,
                    category="excluded",
                    reasons=(f"section_{sec}", "imports_isd_sez"),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R18: Reverse charge in 2B
        if row.reverse_charge:
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=row.id,
                    category="excluded",
                    reasons=("rcm",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R20: Composition / unregistered vendor
        v_info = vendors_by_gstin.get(row.gstin.upper())
        if v_info and v_info.status in ("composition", "unregistered"):
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=row.id,
                    category="excluded",
                    reasons=(f"vendor_{v_info.status}",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R11: Duplicate invoice in 2B
        dup_key = (row.gstin.upper(), row.inv_no_norm, row.doc_type, row.fy)
        dup_core_key = (row.gstin.upper(), row.inv_no_core, row.doc_type, row.fy, row.total)
        if dup_key in seen_2b_keys or (row.inv_no_core and dup_core_key in seen_2b_core_keys):
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=row.id,
                    category="duplicate",
                    reasons=("duplicate_in_2b",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue
        seen_2b_keys.add(dup_key)
        if row.inv_no_core:
            seen_2b_core_keys.add(dup_core_key)

        active_2b.append(row)

    # ------------------------------------------------------------------
    # 2. Books Pre-filtering
    # ------------------------------------------------------------------
    active_books: List[BooksRow] = []
    cancelled_books: List[BooksRow] = []
    seen_books_keys: Set[Tuple[str, str, str, str]] = set()
    seen_books_core_keys: Set[Tuple[str, str, str, str, Decimal]] = set()

    for b_row in sorted_books:
        if b_row.id in decided_duplicate_books:
            results.append(
                ReconResultRecord(
                    books_invoice_id=b_row.id,
                    gstr2b_invoice_id=None,
                    category="duplicate",
                    reasons=("duplicate_in_books", "human_decision"),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R23: Cancelled in books (keep aside to check if it appears in 2B)
        if b_row.is_cancelled or b_row.id in decided_cancelled_books:
            cancelled_books.append(b_row)
            continue

        # R35: Invalid / empty invoice number
        if not b_row.inv_no_norm:
            results.append(
                ReconResultRecord(
                    books_invoice_id=b_row.id,
                    gstr2b_invoice_id=None,
                    category="excluded",
                    reasons=("invalid_invoice_number",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R24: Zero-value / nil invoice
        if _is_nil_row(b_row.taxable, b_row.igst, b_row.cgst, b_row.sgst, b_row.cess, b_row.total):
            nil_count += 1
            results.append(
                ReconResultRecord(
                    books_invoice_id=b_row.id,
                    gstr2b_invoice_id=None,
                    category="excluded",
                    reasons=("nil_invoice",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R17: Dated after period end -> not_due
        if b_row.inv_date > period_end_dt:
            results.append(
                ReconResultRecord(
                    books_invoice_id=b_row.id,
                    gstr2b_invoice_id=None,
                    category="not_due",
                    reasons=("not_due",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R25: Foreign-currency invoices -> excluded as imports
        if b_row.is_foreign_currency or b_row.is_import:
            reason = "foreign_currency_import" if b_row.is_foreign_currency else "imports_isd_sez"
            results.append(
                ReconResultRecord(
                    books_invoice_id=b_row.id,
                    gstr2b_invoice_id=None,
                    category="excluded",
                    reasons=(reason,),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R18: Reverse-charge (RCM)
        if b_row.reverse_charge:
            results.append(
                ReconResultRecord(
                    books_invoice_id=b_row.id,
                    gstr2b_invoice_id=None,
                    category="excluded",
                    reasons=("rcm",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R20: Composition / unregistered vendor
        v_info = vendors_by_gstin.get(b_row.gstin.upper())
        if v_info and v_info.status in ("composition", "unregistered"):
            results.append(
                ReconResultRecord(
                    books_invoice_id=b_row.id,
                    gstr2b_invoice_id=None,
                    category="excluded",
                    reasons=(f"vendor_{v_info.status}",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue

        # R10: Duplicate invoice in books
        dup_key = (b_row.gstin.upper(), b_row.inv_no_norm, b_row.doc_type, b_row.fy)
        dup_core_key = (
            b_row.gstin.upper(),
            b_row.inv_no_core,
            b_row.doc_type,
            b_row.fy,
            b_row.total,
        )
        if dup_key in seen_books_keys or (
            b_row.inv_no_core and dup_core_key in seen_books_core_keys
        ):
            results.append(
                ReconResultRecord(
                    books_invoice_id=b_row.id,
                    gstr2b_invoice_id=None,
                    category="duplicate",
                    reasons=("duplicate_in_books",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )
            continue
        seen_books_keys.add(dup_key)
        if b_row.inv_no_core:
            seen_books_core_keys.add(dup_core_key)

        active_books.append(b_row)

    return PrefilterOutcome(
        active_books=active_books,
        cancelled_books=cancelled_books,
        active_gstr2b=active_2b,
        prefilter_results=results,
        nil_ignored_count=nil_count,
    )
