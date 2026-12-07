"""
Pure Reconciliation Engine (`services/recon/core/matcher.py`).
Implements Passes 1-4, Look-back (R16), One-to-One conflict resolution (R32),
Human Decisions (R33), Netting (R13), and Derived Values (Section 8.1).
Zero I/O imports. Strictly typed for `mypy --strict`.
"""

from calendar import monthrange
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from itertools import combinations
from typing import Any, Dict, List, Optional, Set, Tuple

from rapidfuzz import fuzz

from app.services.recon.core.dates import (
    check_180_day_rule,
    compute_chase_eligible_from,
    compute_itc_deadline,
    date_closeness,
)
from app.services.recon.core.gstin import is_single_char_typo, validate_gstin
from app.services.recon.core.money import (
    ZERO_MONEY,
    amount_closeness,
    quantize_money,
    within_tolerance,
)
from app.services.recon.core.prefilter import prefilter_rows
from app.services.recon.core.types import (
    BooksRow,
    Gstr2bRow,
    ReconDecisionInput,
    ReconOutput,
    ReconResultRecord,
    ReconSettings,
    ReconSummary,
    ResultCategory,
    VendorExposure,
    VendorInfo,
)

ONE_SCORE = Decimal("1.000")
MATCHED_THRESHOLD = Decimal("0.950")
PROBABLE_THRESHOLD = Decimal("0.750")


@dataclass(frozen=True)
class _CandidatePair:
    b_idx: int
    g_idx: int
    score: Decimal
    pass_no: int
    earliest_date: date
    reasons: Tuple[str, ...]
    flags: Tuple[str, ...]
    force_probable: bool = False


def _tax_amount(igst: Decimal, cgst: Decimal, sgst: Decimal, cess: Decimal) -> Decimal:
    return igst + cgst + sgst + cess


def _is_tax_head_mismatch(b: BooksRow, g: Gstr2bRow) -> bool:
    """R04: IGST in one vs CGST+SGST in the other."""
    b_igst_only = b.igst > ZERO_MONEY and b.cgst == ZERO_MONEY and b.sgst == ZERO_MONEY
    b_cs_only = (b.cgst > ZERO_MONEY or b.sgst > ZERO_MONEY) and b.igst == ZERO_MONEY

    g_igst_only = g.igst > ZERO_MONEY and g.cgst == ZERO_MONEY and g.sgst == ZERO_MONEY
    g_cs_only = (g.cgst > ZERO_MONEY or g.sgst > ZERO_MONEY) and g.igst == ZERO_MONEY

    return (b_igst_only and g_cs_only) or (b_cs_only and g_igst_only)


def _classify_pair(
    b: BooksRow,
    g: Gstr2bRow,
    score: Decimal,
    pass_no: int,
    settings: ReconSettings,
    extra_reasons: Tuple[str, ...],
    extra_flags: Tuple[str, ...],
    force_probable: bool,
    vendors_by_gstin: Dict[str, VendorInfo],
    as_of_date: date,
) -> ReconResultRecord:
    reasons: List[str] = list(extra_reasons)
    flags: List[str] = list(extra_flags)

    v_info = vendors_by_gstin.get(b.gstin.upper()) or vendors_by_gstin.get(g.gstin.upper())
    if v_info and v_info.status == "gstin_inactive":
        flags.append("gstin_inactive")

    total_diff = b.total - g.total
    taxable_diff = b.taxable - g.taxable
    b_tax = _tax_amount(b.igst, b.cgst, b.sgst, b.cess)
    g_tax = _tax_amount(g.igst, g.cgst, g.sgst, g.cess)
    tax_diff = b_tax - g_tax

    diff_dict: Dict[str, Any] = {
        "total_diff": str(total_diff),
        "taxable_diff": str(taxable_diff),
        "tax_diff": str(tax_diff),
        "igst_diff": str(b.igst - g.igst),
        "cgst_diff": str(b.cgst - g.cgst),
        "sgst_diff": str(b.sgst - g.sgst),
    }

    # R38: POS mismatch
    if b.pos and g.pos and b.pos.strip().upper() != g.pos.strip().upper():
        if "pos_mismatch" not in reasons:
            reasons.append("pos_mismatch")
        flags.append("pos_mismatch")

    # R03: Rounding note if small non-zero diff within tolerance
    if (
        total_diff != ZERO_MONEY
        and within_tolerance(b.total, g.total, settings.amount_tolerance_total)
        and "rounding" not in reasons
    ):
        reasons.append("rounding")

    # Determine category
    category: ResultCategory
    if not g.itc_available:
        # R21: 2B marks ITC unavailable
        category = "itc_not_available"
        itc_rsn = g.itc_reason or "itc_not_available"
        if itc_rsn not in reasons:
            reasons.append(itc_rsn)
    elif _is_tax_head_mismatch(b, g):
        # R04: Tax head mismatch
        category = "mismatch"
        if "tax_head" not in reasons:
            reasons.append("tax_head")
    elif not within_tolerance(b.total, g.total, settings.amount_tolerance_total):
        # R05: Rate / amount mismatch
        category = "mismatch"
        if within_tolerance(b.taxable, g.taxable, settings.taxable_value_tolerance):
            if "rate" not in reasons:
                reasons.append("rate")
        else:
            if "amount_mismatch" not in reasons:
                reasons.append("amount_mismatch")
    elif force_probable or score < MATCHED_THRESHOLD:
        category = "probable"
    else:
        category = "matched"

    itc_deadline = compute_itc_deadline(
        b.fy, settings.itc_deadline_mode, settings.annual_return_date
    )
    payment_180_flag = check_180_day_rule(b.inv_date, b.paid_date, as_of_date)

    return ReconResultRecord(
        books_invoice_id=b.id,
        gstr2b_invoice_id=g.id,
        category=category,
        reasons=tuple(reasons),
        score=score,
        pass_no=pass_no,
        diff=diff_dict,
        flags=tuple(flags),
        itc_at_risk=ZERO_MONEY,
        itc_deadline=itc_deadline,
        payment_180_flag=payment_180_flag,
    )


def _resolve_candidates_one_to_one(
    candidates: List[_CandidatePair],
    matched_b: Set[int],
    matched_g: Set[int],
    books_list: List[BooksRow],
    gstr2b_list: List[Gstr2bRow],
) -> List[_CandidatePair]:
    """
    R32: One-to-one conflict resolution.
    Sorted deterministically by (-score, earliest_date, books_id, gstr2b_id).
    """
    ordered = sorted(
        candidates,
        key=lambda c: (
            -c.score,
            c.earliest_date,
            books_list[c.b_idx].id,
            gstr2b_list[c.g_idx].id,
        ),
    )
    accepted: List[_CandidatePair] = []
    for cand in ordered:
        if cand.b_idx in matched_b or cand.g_idx in matched_g:
            continue
        matched_b.add(cand.b_idx)
        matched_g.add(cand.g_idx)
        accepted.append(cand)
    return accepted


def _effective_books_date(b: BooksRow, settings: ReconSettings) -> date:
    if settings.use_posting_date_fallback and b.posting_date is not None:
        return b.posting_date
    return b.inv_date


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def reconcile(
    books: List[BooksRow],
    gstr2b: List[Gstr2bRow],
    period: date,
    vendors: Optional[List[VendorInfo]] = None,
    settings: Optional[ReconSettings] = None,
    decisions: Optional[List[ReconDecisionInput]] = None,
    lookback_gstr2b: Optional[List[Gstr2bRow]] = None,
    as_of_date: Optional[date] = None,
    dry_run: bool = False,
) -> ReconOutput:
    """
    Pure, deterministic, order-independent reconciliation engine.
    Implements Passes 1-4, Look-back (R16), Conflict Resolution (R32),
    Human Decisions (R33), Netting (R13), and Derived Values (Section 8.1).
    """
    cfg = settings or ReconSettings()
    dec_list = decisions or []
    vendor_list = vendors or []
    lookback_list = lookback_gstr2b or []

    last_day = monthrange(period.year, period.month)[1]
    effective_as_of = as_of_date or date(period.year, period.month, last_day)

    vendors_by_gstin: Dict[str, VendorInfo] = {v.gstin.upper(): v for v in vendor_list}

    # Build forbidden pairs from human decisions (R33)
    forbidden_pairs: Set[Tuple[str, str]] = {
        (d.books_key, d.gstr2b_key)
        for d in dec_list
        if d.decision == "not_match" and d.books_key and d.gstr2b_key
    }
    forced_pairs: List[Tuple[str, str, str]] = [
        (d.books_key, d.gstr2b_key, d.reason)
        for d in dec_list
        if d.decision == "match" and d.books_key and d.gstr2b_key
    ]

    # Step 1: Pre-filter and tag
    pre = prefilter_rows(books, gstr2b, period, vendors_by_gstin, dec_list)
    results: List[ReconResultRecord] = list(pre.prefilter_results)

    active_b = pre.active_books
    active_g = pre.active_gstr2b
    matched_b: Set[int] = set()
    matched_g: Set[int] = set()

    b_idx_by_id: Dict[str, int] = {b.id: idx for idx, b in enumerate(active_b)}
    g_idx_by_id: Dict[str, int] = {g.id: idx for idx, g in enumerate(active_g)}

    # Step 2: Apply forced human decisions (R33)
    for b_key, g_key, d_reason in forced_pairs:
        bi = b_idx_by_id.get(b_key)
        gi = g_idx_by_id.get(g_key)
        if bi is not None and gi is not None and bi not in matched_b and gi not in matched_g:
            matched_b.add(bi)
            matched_g.add(gi)
            rsn = ("human_decision", d_reason) if d_reason else ("human_decision",)
            results.append(
                _classify_pair(
                    active_b[bi],
                    active_g[gi],
                    ONE_SCORE,
                    0,
                    cfg,
                    rsn,
                    ("human_decision",),
                    False,
                    vendors_by_gstin,
                    effective_as_of,
                )
            )

    # ------------------------------------------------------------------
    # Pass 1 (Exact): same GSTIN, inv_no_norm, doc_type, fy; amount/taxable within tol
    # ------------------------------------------------------------------
    g_pass1_index: Dict[Tuple[str, str, str, str], List[int]] = defaultdict(list)
    for gi, g in enumerate(active_g):
        if gi in matched_g:
            continue
        g_pass1_index[(g.gstin.upper(), g.inv_no_norm, g.doc_type, g.fy)].append(gi)

    p1_candidates: List[_CandidatePair] = []
    for bi, b in enumerate(active_b):
        if bi in matched_b:
            continue
        key = (b.gstin.upper(), b.inv_no_norm, b.doc_type, b.fy)
        for gi in g_pass1_index.get(key, ()):
            g = active_g[gi]
            if (b.id, g.id) in forbidden_pairs:
                continue
            total_ok = within_tolerance(b.total, g.total, cfg.amount_tolerance_total)
            taxable_ok = within_tolerance(b.taxable, g.taxable, cfg.taxable_value_tolerance)
            if not (total_ok or taxable_ok):
                continue

            # Small penalty for non-zero differences
            penalty = Decimal("0.000")
            if b.total != g.total:
                penalty += Decimal("0.002")
            if b.taxable != g.taxable:
                penalty += Decimal("0.001")
            if b.inv_date != g.inv_date:
                penalty += Decimal("0.001")
            score = max(Decimal("0.950"), ONE_SCORE - penalty)
            p1_candidates.append(
                _CandidatePair(
                    b_idx=bi,
                    g_idx=gi,
                    score=score,
                    pass_no=1,
                    earliest_date=min(b.inv_date, g.inv_date),
                    reasons=(),
                    flags=(),
                )
            )

    for cand in _resolve_candidates_one_to_one(
        p1_candidates, matched_b, matched_g, active_b, active_g
    ):
        results.append(
            _classify_pair(
                active_b[cand.b_idx],
                active_g[cand.g_idx],
                cand.score,
                1,
                cfg,
                cand.reasons,
                cand.flags,
                cand.force_probable,
                vendors_by_gstin,
                effective_as_of,
            )
        )

    # ------------------------------------------------------------------
    # Pass 2 (Core & Fuzzy): same PAN (or 1-char GSTIN typo R07), doc_type,
    # inv_no_core equal or rapidfuzz >= threshold, amount within tol, date within window
    # ------------------------------------------------------------------
    g_by_pan: Dict[Tuple[str, str], List[int]] = defaultdict(list)
    g_by_core_doctype: Dict[Tuple[str, str], List[int]] = defaultdict(list)
    for gi, g in enumerate(active_g):
        if gi in matched_g:
            continue
        if g.pan:
            g_by_pan[(g.pan.upper(), g.doc_type)].append(gi)
        if g.inv_no_core:
            g_by_core_doctype[(g.inv_no_core, g.doc_type)].append(gi)

    p2_candidates: List[_CandidatePair] = []
    for bi, b in enumerate(active_b):
        if bi in matched_b:
            continue
        b_date = _effective_books_date(b, cfg)
        cand_gis: Set[int] = set()
        if b.pan:
            cand_gis.update(g_by_pan.get((b.pan.upper(), b.doc_type), ()))

        # R07: GSTIN typo where PAN might even be affected or checksum invalid
        if not validate_gstin(b.gstin) and b.inv_no_core:
            for gi in g_by_core_doctype.get((b.inv_no_core, b.doc_type), ()):
                if gi not in matched_g and is_single_char_typo(b.gstin, active_g[gi].gstin):
                    cand_gis.add(gi)

        for gi in sorted(cand_gis):
            g = active_g[gi]
            if (b.id, g.id) in forbidden_pairs:
                continue
            if not within_tolerance(b.total, g.total, cfg.amount_tolerance_total):
                continue
            if abs((b_date - g.inv_date).days) > cfg.probable_match_date_window_days:
                continue

            if b.inv_no_core and b.inv_no_core == g.inv_no_core:
                inv_sim = 1.0
            else:
                inv_sim = fuzz.ratio(b.inv_no_core, g.inv_no_core) / 100.0
                if inv_sim < cfg.inv_no_fuzzy_threshold:
                    continue

            amt_sim = amount_closeness(b.total, g.total, cfg.amount_tolerance_total)
            dt_sim = date_closeness(b_date, g.inv_date, cfg.probable_match_date_window_days)
            raw_score = 0.5 * inv_sim + 0.3 * amt_sim + 0.2 * dt_sim
            score = Decimal(f"{raw_score:.3f}")
            if score < PROBABLE_THRESHOLD:
                continue

            extra_reasons: List[str] = []
            extra_flags: List[str] = []
            force_prob = False

            if b.gstin.upper() != g.gstin.upper():
                if not validate_gstin(b.gstin) or is_single_char_typo(b.gstin, g.gstin):
                    extra_reasons.append("gstin_mismatch")
                    extra_flags.append("gstin_mismatch")
                    force_prob = True
                else:
                    # R08: Cross-GSTIN under same PAN
                    extra_reasons.append("cross_gstin_pan_match")
                    extra_flags.append("cross_gstin_pan_match")
                    force_prob = True

            if b.fy != g.fy:
                # R02: Same invoice number across different financial years
                extra_reasons.append("fy_mismatch")
                force_prob = True

            if b.inv_date != g.inv_date and b_date == g.inv_date:
                # R06: Matched via posting date fallback
                extra_reasons.append("posting_date_match")

            p2_candidates.append(
                _CandidatePair(
                    b_idx=bi,
                    g_idx=gi,
                    score=score,
                    pass_no=2,
                    earliest_date=min(b.inv_date, g.inv_date),
                    reasons=tuple(extra_reasons),
                    flags=tuple(extra_flags),
                    force_probable=force_prob,
                )
            )

    for cand in _resolve_candidates_one_to_one(
        p2_candidates, matched_b, matched_g, active_b, active_g
    ):
        results.append(
            _classify_pair(
                active_b[cand.b_idx],
                active_g[cand.g_idx],
                cand.score,
                2,
                cfg,
                cand.reasons,
                cand.flags,
                cand.force_probable,
                vendors_by_gstin,
                effective_as_of,
            )
        )

    # ------------------------------------------------------------------
    # Pass 3 (Amount & Date only): same GSTIN or PAN, amount within tol, date within window
    # ------------------------------------------------------------------
    p3_g_by_entity: Dict[Tuple[str, str], List[int]] = defaultdict(list)
    for gi, g in enumerate(active_g):
        if gi in matched_g:
            continue
        entity = g.pan.upper() if g.pan else g.gstin.upper()
        p3_g_by_entity[(entity, g.doc_type)].append(gi)

    p3_candidates: List[_CandidatePair] = []
    for bi, b in enumerate(active_b):
        if bi in matched_b:
            continue
        b_date = _effective_books_date(b, cfg)
        entity = b.pan.upper() if b.pan else b.gstin.upper()
        for gi in p3_g_by_entity.get((entity, b.doc_type), ()):
            if gi in matched_g:
                continue
            g = active_g[gi]
            if (b.id, g.id) in forbidden_pairs:
                continue
            if not within_tolerance(b.total, g.total, cfg.amount_tolerance_total):
                continue
            if abs((b_date - g.inv_date).days) > cfg.probable_match_date_window_days:
                continue

            amt_sim = amount_closeness(b.total, g.total, cfg.amount_tolerance_total)
            dt_sim = date_closeness(b_date, g.inv_date, cfg.probable_match_date_window_days)
            # No invoice number similarity -> capped in probable band [0.750, 0.899]
            raw_score = 0.5 * 0.60 + 0.3 * amt_sim + 0.2 * dt_sim
            score = max(PROBABLE_THRESHOLD, min(Decimal("0.899"), Decimal(f"{raw_score:.3f}")))

            p3_candidates.append(
                _CandidatePair(
                    b_idx=bi,
                    g_idx=gi,
                    score=score,
                    pass_no=3,
                    earliest_date=min(b.inv_date, g.inv_date),
                    reasons=("number_differs",),
                    flags=(),
                    force_probable=True,
                )
            )

    for cand in _resolve_candidates_one_to_one(
        p3_candidates, matched_b, matched_g, active_b, active_g
    ):
        results.append(
            _classify_pair(
                active_b[cand.b_idx],
                active_g[cand.g_idx],
                cand.score,
                3,
                cfg,
                cand.reasons,
                cand.flags,
                True,
                vendors_by_gstin,
                effective_as_of,
            )
        )

    # ------------------------------------------------------------------
    # Pass 4 (Many-to-One / One-to-Many, R12, R39):
    # Same GSTIN, doc_type, sum of up to 5 lines equals 1 counterpart within tolerance
    # ------------------------------------------------------------------
    unmatched_b_by_gstin: Dict[Tuple[str, str], List[int]] = defaultdict(list)
    for bi, b in enumerate(active_b):
        if bi not in matched_b:
            unmatched_b_by_gstin[(b.gstin.upper(), b.doc_type)].append(bi)

    unmatched_g_by_gstin: Dict[Tuple[str, str], List[int]] = defaultdict(list)
    for gi, g in enumerate(active_g):
        if gi not in matched_g:
            unmatched_g_by_gstin[(g.gstin.upper(), g.doc_type)].append(gi)

    # Many books -> One 2B
    for p4_key, gis in sorted(unmatched_g_by_gstin.items()):
        bis = unmatched_b_by_gstin.get(p4_key, [])
        if len(bis) < 2:
            continue
        for gi in gis:
            if gi in matched_g:
                continue
            g = active_g[gi]
            avail_bis = [
                bi
                for bi in bis
                if bi not in matched_b
                and (active_b[bi].id, g.id) not in forbidden_pairs
                and abs((_effective_books_date(active_b[bi], cfg) - g.inv_date).days)
                <= cfg.probable_match_date_window_days
            ]
            if len(avail_bis) < 2:
                continue
            # Cap search pool for performance on huge vendors (R36)
            pool = avail_bis[:25]
            found_combo: Optional[Tuple[int, ...]] = None
            for k in range(2, min(5, len(pool)) + 1):
                for combo in combinations(pool, k):
                    sum_total = sum((active_b[i].total for i in combo), ZERO_MONEY)
                    if within_tolerance(sum_total, g.total, cfg.amount_tolerance_total):
                        found_combo = combo
                        break
                if found_combo is not None:
                    break
            if found_combo is not None:
                matched_g.add(gi)
                for bi in found_combo:
                    matched_b.add(bi)
                sum_total = sum((active_b[i].total for i in found_combo), ZERO_MONEY)
                results.append(
                    ReconResultRecord(
                        books_invoice_id=active_b[found_combo[0]].id,
                        gstr2b_invoice_id=g.id,
                        category="probable",
                        reasons=("split_or_consolidated",),
                        score=Decimal("0.850"),
                        pass_no=4,
                        diff={"total_diff": str(sum_total - g.total)},
                        paired_books_ids=tuple(active_b[i].id for i in found_combo),
                        paired_gstr2b_ids=(g.id,),
                    )
                )

    # One books -> Many 2B
    for p4_key_b, bis in sorted(unmatched_b_by_gstin.items()):
        gis = unmatched_g_by_gstin.get(p4_key_b, [])
        if len(gis) < 2:
            continue
        for bi in bis:
            if bi in matched_b:
                continue
            b = active_b[bi]
            b_date = _effective_books_date(b, cfg)
            avail_gis = [
                gi
                for gi in gis
                if gi not in matched_g
                and (b.id, active_g[gi].id) not in forbidden_pairs
                and abs((b_date - active_g[gi].inv_date).days)
                <= cfg.probable_match_date_window_days
            ]
            if len(avail_gis) < 2:
                continue
            pool = avail_gis[:25]
            found_combo_g: Optional[Tuple[int, ...]] = None
            for k in range(2, min(5, len(pool)) + 1):
                for combo in combinations(pool, k):
                    sum_total = sum((active_g[i].total for i in combo), ZERO_MONEY)
                    if within_tolerance(sum_total, b.total, cfg.amount_tolerance_total):
                        found_combo_g = combo
                        break
                if found_combo_g is not None:
                    break
            if found_combo_g is not None:
                matched_b.add(bi)
                for gi in found_combo_g:
                    matched_g.add(gi)
                sum_total = sum((active_g[i].total for i in found_combo_g), ZERO_MONEY)
                results.append(
                    ReconResultRecord(
                        books_invoice_id=b.id,
                        gstr2b_invoice_id=active_g[found_combo_g[0]].id,
                        category="probable",
                        reasons=("split_or_consolidated",),
                        score=Decimal("0.850"),
                        pass_no=4,
                        diff={"total_diff": str(b.total - sum_total)},
                        paired_books_ids=(b.id,),
                        paired_gstr2b_ids=tuple(active_g[i].id for i in found_combo_g),
                    )
                )

    # ------------------------------------------------------------------
    # Look-back Pass (R16): unmatched Books vs lookback_gstr2b
    # ------------------------------------------------------------------
    if lookback_list:
        lb_sorted = sorted(lookback_list, key=lambda r: (r.inv_date, r.gstin, r.inv_no_norm, r.id))
        lb_index: Dict[Tuple[str, str, str, str], List[int]] = defaultdict(list)
        for li, lg in enumerate(lb_sorted):
            lb_index[(lg.gstin.upper(), lg.inv_no_norm, lg.doc_type, lg.fy)].append(li)

        matched_lb: Set[int] = set()
        for bi, b in enumerate(active_b):
            if bi in matched_b:
                continue
            key = (b.gstin.upper(), b.inv_no_norm, b.doc_type, b.fy)
            for li in lb_index.get(key, ()):
                if li in matched_lb:
                    continue
                lg = lb_sorted[li]
                if (b.id, lg.id) in forbidden_pairs:
                    continue
                if within_tolerance(b.total, lg.total, cfg.amount_tolerance_total):
                    matched_b.add(bi)
                    matched_lb.add(li)
                    results.append(
                        _classify_pair(
                            b,
                            lg,
                            ONE_SCORE,
                            5,
                            cfg,
                            ("carried_forward",),
                            ("carried_forward",),
                            False,
                            vendors_by_gstin,
                            effective_as_of,
                        )
                    )
                    break

    # ------------------------------------------------------------------
    # R23: Cancelled in books -> check if present in unmatched 2B
    # ------------------------------------------------------------------
    unmatched_2b_by_key: Dict[Tuple[str, str, str], int] = {}
    for gi, g in enumerate(active_g):
        if gi not in matched_g:
            unmatched_2b_by_key[(g.gstin.upper(), g.inv_no_norm, g.fy)] = gi

    for cb in pre.cancelled_books:
        match_gi = unmatched_2b_by_key.get((cb.gstin.upper(), cb.inv_no_norm, cb.fy))
        if match_gi is not None and match_gi not in matched_g:
            matched_g.add(match_gi)
            results.append(
                ReconResultRecord(
                    books_invoice_id=cb.id,
                    gstr2b_invoice_id=active_g[match_gi].id,
                    category="mismatch",
                    reasons=("cancelled_in_books",),
                    score=ZERO_MONEY,
                    pass_no=6,
                )
            )
        else:
            results.append(
                ReconResultRecord(
                    books_invoice_id=cb.id,
                    gstr2b_invoice_id=None,
                    category="excluded",
                    reasons=("cancelled_in_books",),
                    score=ZERO_MONEY,
                    pass_no=0,
                )
            )

    # ------------------------------------------------------------------
    # Residuals: missing_in_2b and missing_in_books / itc_not_available
    # ------------------------------------------------------------------
    missing_books_records: List[Tuple[BooksRow, ReconResultRecord]] = []
    for bi, b in enumerate(active_b):
        if bi in matched_b:
            continue
        itc_val = quantize_money(abs(_tax_amount(b.igst, b.cgst, b.sgst, b.cess)))
        deadline = compute_itc_deadline(b.fy, cfg.itc_deadline_mode, cfg.annual_return_date)
        pay_flag = check_180_day_rule(b.inv_date, b.paid_date, effective_as_of)

        reasons_list: List[str] = ["missing_in_2b"]
        if b.doc_type in ("credit_note", "debit_note"):
            reasons_list.append("note_not_reported")

        flags_list: List[str] = list(b.flags)
        v_info = vendors_by_gstin.get(b.gstin.upper())
        if v_info and v_info.status == "gstin_inactive":
            flags_list.append("gstin_inactive")

        # R29: Section 16(4) deadline approaching (<= 30 days) or passed
        if (deadline - effective_as_of).days <= 30:
            flags_list.append("lapse_risk")

        rec = ReconResultRecord(
            books_invoice_id=b.id,
            gstr2b_invoice_id=None,
            category="missing_in_2b",
            reasons=tuple(reasons_list),
            score=ZERO_MONEY,
            pass_no=6,
            flags=tuple(flags_list),
            itc_at_risk=itc_val,
            itc_deadline=deadline,
            payment_180_flag=pay_flag,
        )
        missing_books_records.append((b, rec))
        results.append(rec)

    for gi, g in enumerate(active_g):
        if gi in matched_g:
            continue
        if not g.itc_available:
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=g.id,
                    category="itc_not_available",
                    reasons=(g.itc_reason or "itc_not_available",),
                    score=ZERO_MONEY,
                    pass_no=6,
                )
            )
        else:
            results.append(
                ReconResultRecord(
                    books_invoice_id=None,
                    gstr2b_invoice_id=g.id,
                    category="missing_in_books",
                    reasons=("missing_in_books",),
                    score=ZERO_MONEY,
                    pass_no=6,
                )
            )

    # ------------------------------------------------------------------
    # Netting & Vendor Exposure (R08, R13, R26, R27, R29, Section 8.1)
    # ------------------------------------------------------------------
    entity_groups: Dict[str, List[Tuple[BooksRow, ReconResultRecord]]] = defaultdict(list)
    for b, rec in missing_books_records:
        entity_key = b.pan.upper() if b.pan else b.gstin.upper()
        entity_groups[entity_key].append((b, rec))

    raw_exposures: Dict[
        str, Tuple[Decimal, Decimal, Decimal, Set[str], Optional[date], int, bool, bool]
    ] = {}
    for entity_key, items in entity_groups.items():
        gross = ZERO_MONEY
        cn_sum = ZERO_MONEY
        gstins_set: Set[str] = set()
        earliest_deadline: Optional[date] = None
        max_age = 0
        lapse_risk = False
        inactive = False

        for b, rec in items:
            gstins_set.add(b.gstin.upper())
            if b.doc_type == "credit_note":
                cn_sum += rec.itc_at_risk
            else:
                gross += rec.itc_at_risk
            if rec.itc_deadline is not None:
                if earliest_deadline is None or rec.itc_deadline < earliest_deadline:
                    earliest_deadline = rec.itc_deadline
                if (rec.itc_deadline - effective_as_of).days <= 30:
                    lapse_risk = True
            age_days = max(0, (effective_as_of - b.inv_date).days)
            if age_days > max_age:
                max_age = age_days
            v_info = vendors_by_gstin.get(b.gstin.upper())
            if v_info and v_info.status == "gstin_inactive":
                inactive = True

        net = max(ZERO_MONEY, gross - cn_sum)
        raw_exposures[entity_key] = (
            gross,
            cn_sum,
            net,
            gstins_set,
            earliest_deadline,
            max_age,
            lapse_risk,
            inactive,
        )

    # Compute percentile rank of net_itc_at_risk within company for priority_score
    all_nets = sorted(val[2] for val in raw_exposures.values())
    n_entities = len(all_nets)

    vendor_exposures: Dict[str, VendorExposure] = {}
    for entity_key, (
        gross,
        cn_sum,
        net,
        gstins_set,
        dl,
        max_age,
        lapse,
        inactive,
    ) in raw_exposures.items():
        if n_entities <= 1:
            pct_rank = 1.0 if net > ZERO_MONEY else 0.0
        else:
            rank_idx = sum(1 for x in all_nets if x <= net) - 1
            pct_rank = rank_idx / float(n_entities - 1)

        days_to_dl = (dl - effective_as_of).days if dl is not None else 180
        urgency = _clamp(1.0 - days_to_dl / 180.0, 0.0, 1.0)
        age_factor = _clamp(max_age / 90.0, 0.0, 1.0)
        prio = quantize_money(
            Decimal(str(100.0 * (0.5 * pct_rank + 0.3 * urgency + 0.2 * age_factor)))
        )

        sample_gstin = sorted(gstins_set)[0]
        v_info = vendors_by_gstin.get(sample_gstin)
        v_freq = v_info.filing_frequency if v_info else "monthly"
        chase_dt = compute_chase_eligible_from(
            period, v_freq, cfg.gstr2b_generation_date, cfg.grace_days
        )

        vendor_exposures[entity_key] = VendorExposure(
            pan_or_gstin=entity_key,
            gstins=tuple(sorted(gstins_set)),
            gross_itc_at_risk=quantize_money(gross),
            unmatched_credit_notes=quantize_money(cn_sum),
            net_itc_at_risk=quantize_money(net),
            priority_score=prio,
            chase_eligible_from=chase_dt,
            has_lapse_risk=lapse,
            gstin_inactive=inactive,
        )

    # Sort results deterministically so output is 100% order-independent
    ordered_results = tuple(
        sorted(
            results,
            key=lambda r: (
                r.category,
                r.pass_no,
                r.books_invoice_id or "",
                r.gstr2b_invoice_id or "",
            ),
        )
    )

    counts: Dict[str, int] = defaultdict(int)
    for r in ordered_results:
        counts[r.category] += 1

    total_risk = sum((ve.net_itc_at_risk for ve in vendor_exposures.values()), ZERO_MONEY)

    summary = ReconSummary(
        matched=counts["matched"],
        missing_in_2b=counts["missing_in_2b"],
        missing_in_books=counts["missing_in_books"],
        mismatch=counts["mismatch"],
        probable=counts["probable"],
        excluded=counts["excluded"],
        itc_not_available=counts["itc_not_available"],
        duplicate=counts["duplicate"],
        not_due=counts["not_due"],
        total_books=len(books),
        total_gstr2b=len(gstr2b),
        nil_ignored_count=pre.nil_ignored_count,
        total_itc_at_risk=quantize_money(total_risk),
    )

    return ReconOutput(
        results=ordered_results,
        summary=summary,
        vendor_exposures=vendor_exposures,
        dry_run=dry_run,
    )
