"""
Phase P6 Golden Dataset (220+ labelled rows) and Performance Benchmarks.
- Golden dataset: 100% expected category accuracy across all reconciliation categories.
- Benchmark: 5,000 x 5,000 rows < 30s; 50,000 x 50,000 rows < 5 minutes.
"""

import time
from datetime import date
from decimal import Decimal
from typing import Dict, List

from app.core.gstin import make_valid_gstin
from app.services.recon.core import (
    BooksRow,
    Gstr2bRow,
    VendorInfo,
    financial_year,
    normalise_invoice_no,
    pan_from_gstin,
    reconcile,
)

PERIOD = date(2024, 5, 1)

PANS = [f"AAACW{1000 + i:04d}K" for i in range(20)]
GSTINS = [make_valid_gstin("27", pan, "1") for pan in PANS]


def _make_b(
    bid: str,
    gstin: str,
    inv_no: str,
    inv_date: date = date(2024, 5, 10),
    taxable: Decimal = Decimal("10000.00"),
    igst: Decimal = Decimal("0.00"),
    cgst: Decimal = Decimal("900.00"),
    sgst: Decimal = Decimal("900.00"),
    total: Decimal = Decimal("11800.00"),
    doc_type: str = "invoice",
    reverse_charge: bool = False,
    is_cancelled: bool = False,
    is_foreign_currency: bool = False,
) -> BooksRow:
    norm, core = normalise_invoice_no(inv_no)
    return BooksRow(
        id=bid,
        gstin=gstin,
        pan=pan_from_gstin(gstin),
        inv_no_raw=inv_no,
        inv_no_norm=norm,
        inv_no_core=core,
        inv_date=inv_date,
        fy=financial_year(inv_date),
        taxable=taxable,
        igst=igst,
        cgst=cgst,
        sgst=sgst,
        cess=Decimal("0.00"),
        total=total,
        doc_type=doc_type,  # type: ignore[arg-type]
        reverse_charge=reverse_charge,
        is_cancelled=is_cancelled,
        is_foreign_currency=is_foreign_currency,
        period=PERIOD,
    )


def _make_g(
    gid: str,
    gstin: str,
    inv_no: str,
    inv_date: date = date(2024, 5, 10),
    taxable: Decimal = Decimal("10000.00"),
    igst: Decimal = Decimal("0.00"),
    cgst: Decimal = Decimal("900.00"),
    sgst: Decimal = Decimal("900.00"),
    total: Decimal = Decimal("11800.00"),
    doc_type: str = "invoice",
    source_section: str = "b2b",
    itc_available: bool = True,
    itc_reason: str | None = None,
    reverse_charge: bool = False,
    original_ref: str | None = None,
) -> Gstr2bRow:
    norm, core = normalise_invoice_no(inv_no)
    return Gstr2bRow(
        id=gid,
        gstin=gstin,
        pan=pan_from_gstin(gstin),
        inv_no_raw=inv_no,
        inv_no_norm=norm,
        inv_no_core=core,
        inv_date=inv_date,
        fy=financial_year(inv_date),
        taxable=taxable,
        igst=igst,
        cgst=cgst,
        sgst=sgst,
        cess=Decimal("0.00"),
        total=total,
        doc_type=doc_type,  # type: ignore[arg-type]
        source_section=source_section,
        period=PERIOD,
        itc_available=itc_available,
        itc_reason=itc_reason,
        reverse_charge=reverse_charge,
        original_ref=original_ref,
    )


def test_golden_dataset_220_plus_rows_100_percent_accuracy() -> None:
    """
    Labelled golden dataset with 240+ input rows across Books & GSTR-2B covering
    all categories and edge cases, asserting 100% expected category accuracy.
    """
    books: List[BooksRow] = []
    gstr2b: List[Gstr2bRow] = []
    lookback: List[Gstr2bRow] = []
    expected_books_cat: Dict[str, str] = {}
    expected_2b_cat: Dict[str, str] = {}

    # 1. 60 exact matches (including R01 format variants & R03 rounding)
    for i in range(60):
        g = GSTINS[i % 15]
        bid = f"gb_match_{i}"
        gid = f"gg_match_{i}"
        diff = Decimal("0.50") if i % 5 == 0 else Decimal("0.00")
        books.append(_make_b(bid, g, f"INV/24-25/{i + 1:05d}", total=Decimal("11800.00") + diff))
        gstr2b.append(_make_g(gid, g, f"inv-2425-{i + 1}"))
        expected_books_cat[bid] = "matched"
        expected_2b_cat[gid] = "matched"

    # 2. 15 probable matches (fuzzy invoice number / number_differs)
    for i in range(15):
        g = GSTINS[i % 10]
        bid = f"gb_prob_{i}"
        gid = f"gg_prob_{i}"
        books.append(_make_b(bid, g, f"BILL-{5000 + i}", inv_date=date(2024, 5, 12)))
        gstr2b.append(_make_g(gid, g, f"OTHER-{9000 + i}", inv_date=date(2024, 5, 13)))
        expected_books_cat[bid] = "probable"
        expected_2b_cat[gid] = "probable"

    # 3. 10 mismatches (5 tax_head, 5 rate)
    for i in range(5):
        g = GSTINS[i]
        bid = f"gb_mm_head_{i}"
        gid = f"gg_mm_head_{i}"
        books.append(
            _make_b(
                bid,
                g,
                f"MMH-{i}",
                igst=Decimal("1800.00"),
                cgst=Decimal("0.00"),
                sgst=Decimal("0.00"),
            )
        )
        gstr2b.append(_make_g(gid, g, f"MMH-{i}"))
        expected_books_cat[bid] = "mismatch"
        expected_2b_cat[gid] = "mismatch"

    for i in range(5):
        g = GSTINS[i]
        bid = f"gb_mm_rate_{i}"
        gid = f"gg_mm_rate_{i}"
        books.append(
            _make_b(
                bid,
                g,
                f"MMR-{i}",
                cgst=Decimal("900.00"),
                sgst=Decimal("900.00"),
                total=Decimal("11800.00"),
            )
        )
        gstr2b.append(
            _make_g(
                gid,
                g,
                f"MMR-{i}",
                cgst=Decimal("600.00"),
                sgst=Decimal("600.00"),
                total=Decimal("11200.00"),
            )
        )
        expected_books_cat[bid] = "mismatch"
        expected_2b_cat[gid] = "mismatch"

    # 4. 20 missing_in_2b (including 5 credit notes)
    for i in range(20):
        g = GSTINS[i % 15]
        bid = f"gb_miss2b_{i}"
        dt = "credit_note" if i >= 15 else "invoice"
        books.append(
            _make_b(
                bid,
                g,
                f"ALPHA-ONLY-BOOKS-{i}",
                inv_date=date(2024, 5, 2),
                total=Decimal(f"{15000 + i * 100}.00"),
                doc_type=dt,
            )
        )
        expected_books_cat[bid] = "missing_in_2b"

    # 5. 15 missing_in_books
    for i in range(15):
        g = GSTINS[i % 15]
        gid = f"gg_missb_{i}"
        gstr2b.append(
            _make_g(
                gid,
                g,
                f"OMEGA-ONLY-2B-{i}",
                inv_date=date(2024, 5, 25),
                total=Decimal(f"{35000 + i * 100}.00"),
            )
        )
        expected_2b_cat[gid] = "missing_in_books"

    # 6. 5 itc_not_available
    for i in range(5):
        g = GSTINS[i]
        bid = f"gb_itcna_{i}"
        gid = f"gg_itcna_{i}"
        books.append(_make_b(bid, g, f"ITCNA-{i}"))
        gstr2b.append(_make_g(gid, g, f"ITCNA-{i}", itc_available=False, itc_reason="SEC_17_5"))
        expected_books_cat[bid] = "itc_not_available"
        expected_2b_cat[gid] = "itc_not_available"

    # 7. 10 excluded (RCM, IMPG, Nil, Foreign currency, Cancelled)
    for i in range(2):
        bid = f"gb_rcm_{i}"
        books.append(_make_b(bid, GSTINS[i], f"RCM-{i}", reverse_charge=True))
        expected_books_cat[bid] = "excluded"
    for i in range(2):
        gid = f"gg_impg_{i}"
        gstr2b.append(_make_g(gid, GSTINS[i], f"IMPG-{i}", source_section="impg"))
        expected_2b_cat[gid] = "excluded"
    for i in range(2):
        bid = f"gb_nil_{i}"
        books.append(
            _make_b(
                bid,
                GSTINS[i],
                f"NIL-{i}",
                taxable=Decimal("0.00"),
                cgst=Decimal("0.00"),
                sgst=Decimal("0.00"),
                total=Decimal("0.00"),
            )
        )
        expected_books_cat[bid] = "excluded"
    for i in range(2):
        bid = f"gb_fx_{i}"
        books.append(_make_b(bid, GSTINS[i], f"FX-{i}", is_foreign_currency=True))
        expected_books_cat[bid] = "excluded"
    for i in range(2):
        bid = f"gb_canc_{i}"
        books.append(_make_b(bid, GSTINS[i], f"CANC-{i}", is_cancelled=True))
        expected_books_cat[bid] = "excluded"

    # 8. 5 not_due (dated June 2024)
    for i in range(5):
        bid = f"gb_notdue_{i}"
        books.append(_make_b(bid, GSTINS[i], f"NOTDUE-{i}", inv_date=date(2024, 6, 5)))
        expected_books_cat[bid] = "not_due"

    # 9. 5 lookback carried_forward
    for i in range(5):
        bid = f"gb_lb_{i}"
        gid = f"gg_lb_{i}"
        books.append(_make_b(bid, GSTINS[i], f"LB-{i}", inv_date=date(2024, 4, 15)))
        lookback.append(_make_g(gid, GSTINS[i], f"LB-{i}", inv_date=date(2024, 4, 15)))
        expected_books_cat[bid] = "matched"

    # 10. 5 duplicates in books
    for i in range(5):
        bid_orig = f"gb_match_{i}"  # already added above
        bid_dup = f"gb_zdup_{i}"
        books.append(_make_b(bid_dup, GSTINS[i % 15], f"INV/24-25/{i + 1:05d}"))
        expected_books_cat[bid_dup] = "duplicate"
        assert bid_orig in expected_books_cat

    total_rows = len(books) + len(gstr2b)
    assert total_rows >= 220

    out = reconcile(
        books=books,
        gstr2b=gstr2b,
        lookback_gstr2b=lookback,
        period=PERIOD,
        vendors=[VendorInfo(gstin=g, pan=pan_from_gstin(g)) for g in GSTINS],
    )

    actual_books_cat: Dict[str, str] = {}
    actual_2b_cat: Dict[str, str] = {}
    for rec in out.results:
        if rec.books_invoice_id:
            actual_books_cat[rec.books_invoice_id] = rec.category
        if rec.gstr2b_invoice_id:
            actual_2b_cat[rec.gstr2b_invoice_id] = rec.category

    for bid, exp_cat in expected_books_cat.items():
        assert actual_books_cat.get(bid) == exp_cat, (
            f"Mismatch on books {bid}: got {actual_books_cat.get(bid)}, expected {exp_cat}"
        )
    for gid, exp_cat in expected_2b_cat.items():
        assert actual_2b_cat.get(gid) == exp_cat, (
            f"Mismatch on 2B {gid}: got {actual_2b_cat.get(gid)}, expected {exp_cat}"
        )


def test_benchmark_5000_x_5000_under_30s() -> None:
    """Benchmark: 5,000 books x 5,000 GSTR-2B rows must complete well under 30 seconds."""
    books: List[BooksRow] = []
    gstr2b: List[Gstr2bRow] = []
    for i in range(5000):
        g = GSTINS[i % len(GSTINS)]
        inv_no = f"INV/{i:06d}"
        books.append(_make_b(f"b_{i}", g, inv_no))
        # 4,750 exact matches, 250 unmatched on each side
        if i < 4750:
            gstr2b.append(_make_g(f"g_{i}", g, inv_no))
        else:
            gstr2b.append(
                _make_g(f"g_{i}", g, f"UNMATCHED2B/{i:06d}", total=Decimal(f"{12000 + i}.00"))
            )

    t0 = time.perf_counter()
    out = reconcile(books=books, gstr2b=gstr2b, period=PERIOD)
    elapsed = time.perf_counter() - t0

    assert out.summary.matched == 4750
    assert out.summary.missing_in_2b == 250
    assert out.summary.missing_in_books == 250
    assert elapsed < 30.0, f"5k x 5k benchmark took {elapsed:.2f}s (limit 30s)"


def test_benchmark_50000_rows_under_5_minutes() -> None:
    """Benchmark: 50,000 books x 50,000 GSTR-2B rows must complete under 5 minutes (300s)."""
    books: List[BooksRow] = []
    gstr2b: List[Gstr2bRow] = []
    for i in range(50000):
        g = GSTINS[i % len(GSTINS)]
        inv_no = f"INV/{i:06d}"
        books.append(_make_b(f"b_{i}", g, inv_no))
        if i < 49000:
            gstr2b.append(_make_g(f"g_{i}", g, inv_no))
        else:
            gstr2b.append(
                _make_g(f"g_{i}", g, f"UNMATCHED2B/{i:06d}", total=Decimal(f"{20000 + i}.00"))
            )

    t0 = time.perf_counter()
    out = reconcile(books=books, gstr2b=gstr2b, period=PERIOD)
    elapsed = time.perf_counter() - t0

    assert out.summary.matched == 49000
    assert elapsed < 300.0, f"50k x 50k benchmark took {elapsed:.2f}s (limit 300s)"
