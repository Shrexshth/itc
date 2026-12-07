"""
Reconciliation Router (Phase P7).
Endpoints:
- POST /recon/runs (supports dry_run R40)
- GET /recon/runs
- GET /recon/runs/{run_id}
- GET /recon/runs/{run_id}/diff (R34)
- GET /recon/runs/{run_id}/results (server-side pagination, filters, group_by_vendor R36)
- GET /recon/review (review queue)
- POST /recon/results/{result_id}/decision (R33 persist + audit)
- POST /recon/results/{result_id}/undo
- GET /recon/runs/{run_id}/export (.xlsx with U15 injection protection)
"""

import io
import math
import uuid
from collections import defaultdict
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional

import openpyxl
from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import utc_now
from app.core.deps import get_db, require_permission_dep
from app.core.errors import ForbiddenError, NotFoundError, ValidationError
from app.core.tenancy import TenantContext
from app.db.models import (
    BooksInvoice,
    Gstr2bInvoice,
    ReconDecision,
    ReconResult,
    ReconRun,
    Upload,
    Vendor,
)
from app.schemas.recon import (
    ReconDecisionIn,
    ReconDecisionOut,
    ReconDiffOut,
    ReconInvoiceSnapshot,
    ReconResultOut,
    ReconResultsPageOut,
    ReconRunCreateIn,
    ReconRunOut,
    VendorGroupSummaryOut,
)
from app.services.audit import record_audit_log
from app.services.recon.core.normalise import sanitize_export_cell
from app.services.recon.runner import execute_reconciliation_run, make_stable_invoice_key

router = APIRouter(prefix="/recon", tags=["reconciliation"])


def _to_books_snap(b: Optional[BooksInvoice]) -> Optional[ReconInvoiceSnapshot]:
    if b is None:
        return None
    return ReconInvoiceSnapshot(
        id=b.id,
        gstin=b.gstin,
        pan=b.pan,
        inv_no_raw=b.inv_no_raw,
        inv_no_norm=b.inv_no_norm,
        inv_date=b.inv_date,
        taxable=b.taxable,
        igst=b.igst,
        cgst=b.cgst,
        sgst=b.sgst,
        cess=b.cess,
        total=b.total,
        doc_type=b.doc_type,
        pos=None,
        reverse_charge=False,
    )


def _to_g2b_snap(g: Optional[Gstr2bInvoice]) -> Optional[ReconInvoiceSnapshot]:
    if g is None:
        return None
    return ReconInvoiceSnapshot(
        id=g.id,
        gstin=g.gstin,
        pan=g.pan,
        inv_no_raw=g.inv_no_raw,
        inv_no_norm=g.inv_no_norm,
        inv_date=g.inv_date,
        taxable=g.taxable,
        igst=g.igst,
        cgst=g.cgst,
        sgst=g.sgst,
        cess=g.cess,
        total=g.total,
        doc_type=g.doc_type,
        pos=g.pos,
        reverse_charge=g.reverse_charge,
    )


async def _hydrate_results(
    db: AsyncSession,
    company_id: uuid.UUID,
    rows: List[ReconResult],
) -> List[ReconResultOut]:
    if not rows:
        return []

    b_ids = [r.books_invoice_id for r in rows if r.books_invoice_id is not None]
    g_ids = [r.gstr2b_invoice_id for r in rows if r.gstr2b_invoice_id is not None]

    books_map: Dict[uuid.UUID, BooksInvoice] = {}
    if b_ids:
        b_res = await db.execute(
            select(BooksInvoice).where(
                BooksInvoice.company_id == company_id,
                BooksInvoice.id.in_(b_ids),
            )
        )
        books_map = {b.id: b for b in b_res.scalars().all()}

    g2b_map: Dict[uuid.UUID, Gstr2bInvoice] = {}
    if g_ids:
        g_res = await db.execute(
            select(Gstr2bInvoice).where(
                Gstr2bInvoice.company_id == company_id,
                Gstr2bInvoice.id.in_(g_ids),
            )
        )
        g2b_map = {g.id: g for g in g_res.scalars().all()}

    gstins = set()
    for b in books_map.values():
        gstins.add(b.gstin.upper())
    for g in g2b_map.values():
        gstins.add(g.gstin.upper())

    vendor_names: Dict[str, str] = {}
    if gstins:
        v_res = await db.execute(
            select(Vendor.gstin, Vendor.name).where(
                Vendor.company_id == company_id,
                Vendor.gstin.in_(list(gstins)),
            )
        )
        vendor_names = {gstin.upper(): name for gstin, name in v_res.all()}

    hydrated: List[ReconResultOut] = []
    for r in rows:
        b_obj = books_map.get(r.books_invoice_id) if r.books_invoice_id else None
        g_obj = g2b_map.get(r.gstr2b_invoice_id) if r.gstr2b_invoice_id else None
        primary_gstin = (b_obj.gstin if b_obj else (g_obj.gstin if g_obj else "")).upper()
        v_name = vendor_names.get(primary_gstin)
        hydrated.append(
            ReconResultOut(
                id=r.id,
                run_id=r.run_id,
                books_invoice_id=r.books_invoice_id,
                gstr2b_invoice_id=r.gstr2b_invoice_id,
                category=r.category,
                reasons=list(r.reasons or []),
                score=r.score,
                pass_no=r.pass_no,
                diff=r.diff,
                review_status=r.review_status,
                reviewed_by=r.reviewed_by,
                reviewed_at=r.reviewed_at,
                vendor_name=v_name,
                books_invoice=_to_books_snap(b_obj),
                gstr2b_invoice=_to_g2b_snap(g_obj),
            )
        )
    return hydrated


@router.post("/runs", response_model=ReconRunOut, status_code=status.HTTP_201_CREATED)
async def create_recon_run(
    payload: ReconRunCreateIn,
    ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> ReconRunOut:
    """Launch a reconciliation run (or dry-run preview if dry_run=true per R40)."""
    run_obj, output, books_up, g2b_up = await execute_reconciliation_run(
        db=db,
        company_id=ctx.company_id,
        period=payload.period,
        books_upload_id=payload.books_upload_id,
        gstr2b_upload_id=payload.gstr2b_upload_id,
        triggered_by=ctx.user_id,
        dry_run=payload.dry_run,
        use_posting_date_fallback=payload.use_posting_date_fallback,
    )

    if payload.dry_run or run_obj is None:
        now = utc_now()
        dry_id = uuid.uuid4()
        summary_dict: Dict[str, Any] = {
            "matched": output.summary.matched,
            "missing_in_2b": output.summary.missing_in_2b,
            "missing_in_books": output.summary.missing_in_books,
            "mismatch": output.summary.mismatch,
            "probable": output.summary.probable,
            "excluded": output.summary.excluded,
            "itc_not_available": output.summary.itc_not_available,
            "duplicate": output.summary.duplicate,
            "not_due": output.summary.not_due,
            "total_books": output.summary.total_books,
            "total_gstr2b": output.summary.total_gstr2b,
            "nil_ignored_count": output.summary.nil_ignored_count,
            "total_itc_at_risk": str(output.summary.total_itc_at_risk),
        }
        dry_items = [
            ReconResultOut(
                id=uuid.uuid4(),
                run_id=dry_id,
                books_invoice_id=uuid.UUID(rec.books_invoice_id) if rec.books_invoice_id else None,
                gstr2b_invoice_id=uuid.UUID(rec.gstr2b_invoice_id)
                if rec.gstr2b_invoice_id
                else None,
                category=rec.category,
                reasons=list(rec.reasons),
                score=rec.score,
                pass_no=rec.pass_no,
                diff=rec.diff,
                review_status="none",
            )
            for rec in output.results[:100]
        ]
        return ReconRunOut(
            id=dry_id,
            company_id=ctx.company_id,
            period=date(payload.period.year, payload.period.month, 1),
            books_upload_id=books_up.id if books_up else None,
            gstr2b_upload_id=g2b_up.id if g2b_up else None,
            books_upload_version=books_up.version if books_up else None,
            gstr2b_upload_version=g2b_up.version if g2b_up else None,
            settings_snapshot={},
            status="dry_run",
            summary=summary_dict,
            started_at=now,
            finished_at=now,
            triggered_by=ctx.user_id,
            created_at=now,
            dry_run=True,
            dry_run_results=dry_items,
        )

    return ReconRunOut(
        id=run_obj.id,
        company_id=run_obj.company_id,
        period=run_obj.period,
        books_upload_id=run_obj.books_upload_id,
        gstr2b_upload_id=run_obj.gstr2b_upload_id,
        books_upload_version=books_up.version if books_up else None,
        gstr2b_upload_version=g2b_up.version if g2b_up else None,
        settings_snapshot=run_obj.settings_snapshot,
        status=run_obj.status,
        summary=run_obj.summary,
        started_at=run_obj.started_at,
        finished_at=run_obj.finished_at,
        triggered_by=run_obj.triggered_by,
        created_at=run_obj.created_at,
        dry_run=False,
    )


@router.get("/runs", response_model=List[ReconRunOut])
async def list_recon_runs(
    period: Optional[date] = Query(None),
    ctx: TenantContext = Depends(require_permission_dep("reports_view")),
    db: AsyncSession = Depends(get_db),
) -> List[ReconRunOut]:
    query = select(ReconRun).where(ReconRun.company_id == ctx.company_id)
    if period is not None:
        query = query.where(ReconRun.period == date(period.year, period.month, 1))
    query = query.order_by(desc(ReconRun.created_at)).limit(50)
    res = await db.execute(query)
    runs = list(res.scalars().all())

    upload_ids = set()
    for r in runs:
        if r.books_upload_id:
            upload_ids.add(r.books_upload_id)
        if r.gstr2b_upload_id:
            upload_ids.add(r.gstr2b_upload_id)
    versions: Dict[uuid.UUID, int] = {}
    if upload_ids:
        u_res = await db.execute(
            select(Upload.id, Upload.version).where(
                Upload.company_id == ctx.company_id,
                Upload.id.in_(list(upload_ids)),
            )
        )
        versions = dict(u_res.all())

    return [
        ReconRunOut(
            id=r.id,
            company_id=r.company_id,
            period=r.period,
            books_upload_id=r.books_upload_id,
            gstr2b_upload_id=r.gstr2b_upload_id,
            books_upload_version=versions.get(r.books_upload_id) if r.books_upload_id else None,
            gstr2b_upload_version=versions.get(r.gstr2b_upload_id) if r.gstr2b_upload_id else None,
            settings_snapshot=r.settings_snapshot,
            status=r.status,
            summary=r.summary,
            started_at=r.started_at,
            finished_at=r.finished_at,
            triggered_by=r.triggered_by,
            created_at=r.created_at,
        )
        for r in runs
    ]


@router.get("/runs/{run_id}", response_model=ReconRunOut)
async def get_recon_run(
    run_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission_dep("reports_view")),
    db: AsyncSession = Depends(get_db),
) -> ReconRunOut:
    res = await db.execute(
        select(ReconRun).where(ReconRun.id == run_id, ReconRun.company_id == ctx.company_id)
    )
    run_obj = res.scalar_one_or_none()
    if run_obj is None:
        raise NotFoundError("Reconciliation run not found")

    b_ver: Optional[int] = None
    g_ver: Optional[int] = None
    if run_obj.books_upload_id:
        u_res = await db.execute(select(Upload.version).where(Upload.id == run_obj.books_upload_id))
        b_ver = u_res.scalar_one_or_none()
    if run_obj.gstr2b_upload_id:
        u_res = await db.execute(
            select(Upload.version).where(Upload.id == run_obj.gstr2b_upload_id)
        )
        g_ver = u_res.scalar_one_or_none()

    return ReconRunOut(
        id=run_obj.id,
        company_id=run_obj.company_id,
        period=run_obj.period,
        books_upload_id=run_obj.books_upload_id,
        gstr2b_upload_id=run_obj.gstr2b_upload_id,
        books_upload_version=b_ver,
        gstr2b_upload_version=g_ver,
        settings_snapshot=run_obj.settings_snapshot,
        status=run_obj.status,
        summary=run_obj.summary,
        started_at=run_obj.started_at,
        finished_at=run_obj.finished_at,
        triggered_by=run_obj.triggered_by,
        created_at=run_obj.created_at,
    )


@router.get("/runs/{run_id}/diff", response_model=ReconDiffOut)
async def get_recon_run_diff(
    run_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission_dep("reports_view")),
    db: AsyncSession = Depends(get_db),
) -> ReconDiffOut:
    """R34: Version diff between this run and the immediately preceding run for the same period."""
    res = await db.execute(
        select(ReconRun).where(ReconRun.id == run_id, ReconRun.company_id == ctx.company_id)
    )
    curr = res.scalar_one_or_none()
    if curr is None:
        raise NotFoundError("Reconciliation run not found")

    prev_res = await db.execute(
        select(ReconRun)
        .where(
            ReconRun.company_id == ctx.company_id,
            ReconRun.period == curr.period,
            ReconRun.created_at < curr.created_at,
        )
        .order_by(desc(ReconRun.created_at))
        .limit(1)
    )
    prev = prev_res.scalar_one_or_none()
    if prev is None:
        return ReconDiffOut(run_id=curr.id)

    curr_rows_res = await db.execute(select(ReconResult).where(ReconResult.run_id == curr.id))
    prev_rows_res = await db.execute(select(ReconResult).where(ReconResult.run_id == prev.id))
    curr_hydrated = await _hydrate_results(db, ctx.company_id, list(curr_rows_res.scalars().all()))
    prev_hydrated = await _hydrate_results(db, ctx.company_id, list(prev_rows_res.scalars().all()))

    def _inv_key(item: ReconResultOut) -> Optional[str]:
        inv = item.books_invoice or item.gstr2b_invoice
        if inv is None:
            return None
        return f"{inv.gstin}|{inv.inv_no_norm}"

    prev_by_key: Dict[str, str] = {}
    for p in prev_hydrated:
        k = _inv_key(p)
        if k:
            prev_by_key[k] = p.category

    newly_matched = 0
    newly_missing = 0
    resolved_count = 0
    changed: List[Dict[str, Any]] = []

    for c in curr_hydrated:
        k = _inv_key(c)
        if not k:
            continue
        old_cat = prev_by_key.get(k)
        if old_cat != c.category:
            if c.category == "matched" and old_cat is not None:
                newly_matched += 1
                if old_cat in ("missing_in_2b", "probable", "mismatch"):
                    resolved_count += 1
            elif c.category == "missing_in_2b" and old_cat != "missing_in_2b":
                newly_missing += 1
            changed.append(
                {
                    "key": k,
                    "from_category": old_cat,
                    "to_category": c.category,
                    "reasons": c.reasons,
                }
            )

    return ReconDiffOut(
        run_id=curr.id,
        previous_run_id=prev.id,
        newly_matched=newly_matched,
        newly_missing_in_2b=newly_missing,
        resolved_count=resolved_count,
        changed_items=changed[:50],
    )


@router.get("/runs/{run_id}/results", response_model=ReconResultsPageOut)
async def list_recon_results(
    run_id: uuid.UUID,
    category: Optional[str] = Query(None),
    vendor: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    reason: Optional[str] = Query(None),
    review_status: Optional[str] = Query(None),
    group_by_vendor: bool = Query(False),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    ctx: TenantContext = Depends(require_permission_dep("reports_view")),
    db: AsyncSession = Depends(get_db),
) -> ReconResultsPageOut:
    """Server-side paginated & filtered reconciliation results (R36)."""
    run_check = await db.execute(
        select(ReconRun.id).where(ReconRun.id == run_id, ReconRun.company_id == ctx.company_id)
    )
    if run_check.scalar_one_or_none() is None:
        raise NotFoundError("Reconciliation run not found")

    stmt = (
        select(ReconResult)
        .outerjoin(BooksInvoice, ReconResult.books_invoice_id == BooksInvoice.id)
        .outerjoin(Gstr2bInvoice, ReconResult.gstr2b_invoice_id == Gstr2bInvoice.id)
        .where(ReconResult.run_id == run_id)
    )

    if category:
        stmt = stmt.where(ReconResult.category == category)
    if review_status:
        stmt = stmt.where(ReconResult.review_status == review_status)
    if reason:
        stmt = stmt.where(ReconResult.reasons.contains([reason]))
    if vendor:
        v_pattern = f"%{vendor.strip().upper()}%"
        stmt = stmt.where(
            or_(
                BooksInvoice.gstin.ilike(v_pattern),
                Gstr2bInvoice.gstin.ilike(v_pattern),
                BooksInvoice.pan.ilike(v_pattern),
                Gstr2bInvoice.pan.ilike(v_pattern),
            )
        )
    if q:
        q_pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                BooksInvoice.inv_no_raw.ilike(q_pattern),
                BooksInvoice.inv_no_norm.ilike(q_pattern),
                BooksInvoice.gstin.ilike(q_pattern),
                Gstr2bInvoice.inv_no_raw.ilike(q_pattern),
                Gstr2bInvoice.inv_no_norm.ilike(q_pattern),
                Gstr2bInvoice.gstin.ilike(q_pattern),
            )
        )

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar_one()

    paged_stmt = (
        stmt.order_by(ReconResult.category, ReconResult.pass_no, ReconResult.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    page_rows = list((await db.execute(paged_stmt)).scalars().all())
    hydrated_items = await _hydrate_results(db, ctx.company_id, page_rows)

    vendor_groups: Optional[List[VendorGroupSummaryOut]] = None
    if group_by_vendor:
        all_rows = list((await db.execute(stmt.limit(5000))).scalars().all())
        all_hydrated = await _hydrate_results(db, ctx.company_id, all_rows)
        grouped: Dict[str, List[ReconResultOut]] = defaultdict(list)
        for item in all_hydrated:
            inv = item.books_invoice or item.gstr2b_invoice
            gstin_key = inv.gstin if inv else "UNKNOWN"
            grouped[gstin_key].append(item)

        vendor_groups = []
        for gstin_key, items_list in sorted(grouped.items()):
            first_inv = items_list[0].books_invoice or items_list[0].gstr2b_invoice
            v_name = items_list[0].vendor_name or gstin_key
            pan_val = first_inv.pan if first_inv else ""
            sum_taxable = Decimal("0.00")
            sum_itc = Decimal("0.00")
            sum_total = Decimal("0.00")
            for it in items_list:
                inv = it.books_invoice or it.gstr2b_invoice
                if inv:
                    sum_taxable += inv.taxable
                    sum_itc += inv.igst + inv.cgst + inv.sgst + inv.cess
                    sum_total += inv.total
            vendor_groups.append(
                VendorGroupSummaryOut(
                    gstin=gstin_key,
                    pan=pan_val,
                    vendor_name=v_name,
                    row_count=len(items_list),
                    total_taxable=sum_taxable,
                    total_itc=sum_itc,
                    total_amount=sum_total,
                )
            )
        vendor_groups.sort(key=lambda vg: vg.total_itc, reverse=True)

    total_pages = max(1, math.ceil(total / page_size))
    return ReconResultsPageOut(
        items=hydrated_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        grouped_by_vendor=vendor_groups,
    )


@router.get("/review", response_model=List[ReconResultOut])
async def get_review_queue(
    run_id: Optional[uuid.UUID] = Query(None),
    include_decided: bool = Query(False),
    ctx: TenantContext = Depends(require_permission_dep("review_decisions")),
    db: AsyncSession = Depends(get_db),
) -> List[ReconResultOut]:
    """Returns probable/mismatch pairs needing review (or from specified run)."""
    target_run_id = run_id
    if target_run_id is None:
        latest_res = await db.execute(
            select(ReconRun.id)
            .where(ReconRun.company_id == ctx.company_id)
            .order_by(desc(ReconRun.created_at))
            .limit(1)
        )
        target_run_id = latest_res.scalar_one_or_none()
        if target_run_id is None:
            return []
    else:
        run_check = await db.execute(
            select(ReconRun.id).where(
                ReconRun.id == target_run_id, ReconRun.company_id == ctx.company_id
            )
        )
        if run_check.scalar_one_or_none() is None:
            raise NotFoundError("Reconciliation run not found")

    stmt = select(ReconResult).where(
        ReconResult.run_id == target_run_id,
        ReconResult.category.in_(["probable", "mismatch"]),
    )
    if not include_decided:
        stmt = stmt.where(ReconResult.review_status == "pending")
    stmt = stmt.order_by(desc(ReconResult.score), ReconResult.id).limit(100)
    rows = list((await db.execute(stmt)).scalars().all())
    return await _hydrate_results(db, ctx.company_id, rows)


@router.post("/results/{result_id}/decision", response_model=ReconDecisionOut)
async def submit_recon_decision(
    result_id: uuid.UUID,
    payload: ReconDecisionIn,
    ctx: TenantContext = Depends(require_permission_dep("review_decisions")),
    db: AsyncSession = Depends(get_db),
) -> ReconDecisionOut:
    """R33: Persist human decision (match, not_match, duplicate, cancelled) with audit log."""
    if ctx.role not in ("admin", "accounts"):
        raise ForbiddenError("Only Admin or Accounts roles can submit review decisions.")

    res = await db.execute(
        select(ReconResult)
        .join(ReconRun, ReconResult.run_id == ReconRun.id)
        .where(ReconResult.id == result_id, ReconRun.company_id == ctx.company_id)
    )
    result_obj = res.scalar_one_or_none()
    if result_obj is None:
        raise NotFoundError("Reconciliation result not found")

    books_inv: Optional[BooksInvoice] = None
    g2b_inv: Optional[Gstr2bInvoice] = None
    if result_obj.books_invoice_id:
        b_res = await db.execute(
            select(BooksInvoice).where(BooksInvoice.id == result_obj.books_invoice_id)
        )
        books_inv = b_res.scalar_one_or_none()
    if result_obj.gstr2b_invoice_id:
        g_res = await db.execute(
            select(Gstr2bInvoice).where(Gstr2bInvoice.id == result_obj.gstr2b_invoice_id)
        )
        g2b_inv = g_res.scalar_one_or_none()

    b_key = (
        make_stable_invoice_key(books_inv.gstin, books_inv.inv_no_norm, books_inv.fy)
        if books_inv
        else ""
    )
    g_key = (
        make_stable_invoice_key(g2b_inv.gstin, g2b_inv.inv_no_norm, g2b_inv.fy) if g2b_inv else ""
    )
    if not b_key and not g_key:
        raise ValidationError("Result has neither books nor GSTR-2B invoice to anchor decision.")

    existing_dec_res = await db.execute(
        select(ReconDecision).where(
            ReconDecision.company_id == ctx.company_id,
            ReconDecision.books_key == b_key,
            ReconDecision.gstr2b_key == g_key,
        )
    )
    dec_obj = existing_dec_res.scalar_one_or_none()
    before_state = (
        {"decision": dec_obj.decision, "review_status": result_obj.review_status}
        if dec_obj
        else {"review_status": result_obj.review_status}
    )

    if dec_obj is None:
        dec_obj = ReconDecision(
            company_id=ctx.company_id,
            books_key=b_key,
            gstr2b_key=g_key,
            decision=payload.decision,
            reason=payload.reason,
            decided_by=ctx.user_id,
        )
        db.add(dec_obj)
    else:
        dec_obj.decision = payload.decision
        dec_obj.reason = payload.reason
        dec_obj.decided_by = ctx.user_id

    new_review_status = "confirmed" if payload.decision == "match" else "rejected"
    result_obj.review_status = new_review_status
    result_obj.reviewed_by = ctx.user_id
    result_obj.reviewed_at = utc_now()

    await db.flush()

    await record_audit_log(
        session=db,
        company_id=ctx.company_id,
        actor_id=ctx.user_id,
        action="recon.decision.submitted",
        entity_type="recon_result",
        entity_id=result_obj.id,
        before=before_state,
        after={"decision": payload.decision, "review_status": new_review_status},
    )
    await db.commit()

    return ReconDecisionOut(
        result_id=result_obj.id,
        decision=payload.decision,
        review_status=new_review_status,
        decision_id=dec_obj.id,
        persisted=True,
    )


@router.post("/results/{result_id}/undo", response_model=ReconDecisionOut)
async def undo_recon_decision(
    result_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission_dep("review_decisions")),
    db: AsyncSession = Depends(get_db),
) -> ReconDecisionOut:
    """Undo a previously submitted review decision and revert status to pending."""
    if ctx.role not in ("admin", "accounts"):
        raise ForbiddenError("Only Admin or Accounts roles can undo review decisions.")

    res = await db.execute(
        select(ReconResult)
        .join(ReconRun, ReconResult.run_id == ReconRun.id)
        .where(ReconResult.id == result_id, ReconRun.company_id == ctx.company_id)
    )
    result_obj = res.scalar_one_or_none()
    if result_obj is None:
        raise NotFoundError("Reconciliation result not found")

    books_inv: Optional[BooksInvoice] = None
    g2b_inv: Optional[Gstr2bInvoice] = None
    if result_obj.books_invoice_id:
        books_inv = (
            await db.execute(
                select(BooksInvoice).where(BooksInvoice.id == result_obj.books_invoice_id)
            )
        ).scalar_one_or_none()
    if result_obj.gstr2b_invoice_id:
        g2b_inv = (
            await db.execute(
                select(Gstr2bInvoice).where(Gstr2bInvoice.id == result_obj.gstr2b_invoice_id)
            )
        ).scalar_one_or_none()

    b_key = (
        make_stable_invoice_key(books_inv.gstin, books_inv.inv_no_norm, books_inv.fy)
        if books_inv
        else ""
    )
    g_key = (
        make_stable_invoice_key(g2b_inv.gstin, g2b_inv.inv_no_norm, g2b_inv.fy) if g2b_inv else ""
    )

    existing_dec = (
        await db.execute(
            select(ReconDecision).where(
                ReconDecision.company_id == ctx.company_id,
                ReconDecision.books_key == b_key,
                ReconDecision.gstr2b_key == g_key,
            )
        )
    ).scalar_one_or_none()

    if existing_dec is not None:
        await db.delete(existing_dec)

    prev_status = result_obj.review_status
    result_obj.review_status = "pending"
    result_obj.reviewed_by = None
    result_obj.reviewed_at = None

    await record_audit_log(
        session=db,
        company_id=ctx.company_id,
        actor_id=ctx.user_id,
        action="recon.decision.undone",
        entity_type="recon_result",
        entity_id=result_obj.id,
        before={"review_status": prev_status},
        after={"review_status": "pending"},
    )
    await db.commit()

    return ReconDecisionOut(
        result_id=result_obj.id,
        decision="undone",
        review_status="pending",
        decision_id=None,
        persisted=False,
    )


@router.get("/runs/{run_id}/export")
async def export_recon_results_xlsx(
    run_id: uuid.UUID,
    category: Optional[str] = Query(None),
    ctx: TenantContext = Depends(require_permission_dep("reports_view")),
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Export reconciliation results as .xlsx with U15 formula injection protection."""
    run_res = await db.execute(
        select(ReconRun).where(ReconRun.id == run_id, ReconRun.company_id == ctx.company_id)
    )
    run_obj = run_res.scalar_one_or_none()
    if run_obj is None:
        raise NotFoundError("Reconciliation run not found")

    stmt = select(ReconResult).where(ReconResult.run_id == run_id)
    if category:
        stmt = stmt.where(ReconResult.category == category)
    stmt = stmt.order_by(ReconResult.category, ReconResult.pass_no, ReconResult.id)
    rows = list((await db.execute(stmt)).scalars().all())
    hydrated = await _hydrate_results(db, ctx.company_id, rows)

    wb = openpyxl.Workbook()
    ws = wb.active
    assert ws is not None
    ws.title = "Reconciliation Results"
    ws.append(
        [
            "Category",
            "Reasons",
            "Score",
            "Pass",
            "Review Status",
            "Vendor Name",
            "Books GSTIN",
            "Books Invoice No",
            "Books Date",
            "Books Taxable",
            "Books Total",
            "2B GSTIN",
            "2B Invoice No",
            "2B Date",
            "2B Taxable",
            "2B Total",
        ]
    )

    for item in hydrated:
        b = item.books_invoice
        g = item.gstr2b_invoice
        ws.append(
            [
                sanitize_export_cell(item.category),
                sanitize_export_cell(", ".join(item.reasons)),
                float(item.score) if item.score is not None else 0.0,
                item.pass_no or 0,
                sanitize_export_cell(item.review_status),
                sanitize_export_cell(item.vendor_name or ""),
                sanitize_export_cell(b.gstin if b else ""),
                sanitize_export_cell(b.inv_no_raw if b else ""),
                b.inv_date.isoformat() if b else "",
                float(b.taxable) if b else 0.0,
                float(b.total) if b else 0.0,
                sanitize_export_cell(g.gstin if g else ""),
                sanitize_export_cell(g.inv_no_raw if g else ""),
                g.inv_date.isoformat() if g else "",
                float(g.taxable) if g else 0.0,
                float(g.total) if g else 0.0,
            ]
        )

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    filename = f"recon_{run_obj.period.isoformat()}_{str(run_obj.id)[:8]}.xlsx"
    return Response(
        content=buf.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
