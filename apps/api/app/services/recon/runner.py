"""
Reconciliation Job Runner & DB Adapter (`services/recon/runner.py`).
Loads tenant-scoped data, applies persisted human decisions (R33), invokes
the pure `services/recon/core` engine, and atomically persists runs, results,
settings snapshots, and audit logs. Supports dry-run mode (R40) and look-back (R16).
"""

import uuid
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import utc_now
from app.core.errors import NotFoundError, ValidationError
from app.core.settings_schema import CompanySettings
from app.db.models import (
    BooksInvoice,
    Company,
    Gstr2bInvoice,
    ReconDecision,
    ReconResult,
    ReconRun,
    Upload,
    Vendor,
)
from app.services.audit import record_audit_log
from app.services.recon.core import (
    BooksRow,
    Gstr2bRow,
    ReconDecisionInput,
    ReconOutput,
    ReconSettings,
    VendorInfo,
    reconcile,
)


def make_stable_invoice_key(gstin: str, inv_no_norm: str, fy: str) -> str:
    """Builds a stable business key so human decisions survive corrected re-uploads (R33 + U02)."""
    return f"{gstin.upper()}|{inv_no_norm}|{fy}"


def _build_recon_settings(
    company_settings: CompanySettings, use_posting_date_fallback: bool = False
) -> Tuple[ReconSettings, Dict[str, Any]]:
    cfg = ReconSettings(
        amount_tolerance_total=company_settings.amount_tolerance_total,
        taxable_value_tolerance=company_settings.taxable_value_tolerance,
        inv_no_fuzzy_threshold=company_settings.inv_no_fuzzy_threshold,
        probable_match_date_window_days=company_settings.probable_match_date_window_days,
        look_back_window_months=company_settings.look_back_window_months,
        grace_days=company_settings.grace_days,
        use_posting_date_fallback=use_posting_date_fallback,
    )
    snapshot = company_settings.model_dump(mode="json")
    snapshot["use_posting_date_fallback"] = use_posting_date_fallback
    return cfg, snapshot


def _subtract_months(period: date, months: int) -> date:
    total_months = period.year * 12 + (period.month - 1) - months
    year = total_months // 12
    month = (total_months % 12) + 1
    return date(year, month, 1)


async def _resolve_upload(
    db: AsyncSession,
    company_id: uuid.UUID,
    kind: str,
    period: date,
    upload_id: Optional[uuid.UUID],
) -> Optional[Upload]:
    if upload_id is not None:
        res = await db.execute(
            select(Upload).where(
                Upload.id == upload_id,
                Upload.company_id == company_id,
                Upload.kind == kind,
            )
        )
        up = res.scalar_one_or_none()
        if up is None:
            raise NotFoundError(f"{kind} upload not found")
        return up

    # Find latest non-superseded parsed upload for this period
    res = await db.execute(
        select(Upload)
        .where(
            Upload.company_id == company_id,
            Upload.kind == kind,
            Upload.period == period,
            Upload.status == "parsed",
        )
        .order_by(desc(Upload.version), desc(Upload.created_at))
        .limit(1)
    )
    return res.scalar_one_or_none()


async def execute_reconciliation_run(
    db: AsyncSession,
    company_id: uuid.UUID,
    period: date,
    books_upload_id: Optional[uuid.UUID] = None,
    gstr2b_upload_id: Optional[uuid.UUID] = None,
    triggered_by: Optional[uuid.UUID] = None,
    dry_run: bool = False,
    use_posting_date_fallback: bool = False,
) -> Tuple[Optional[ReconRun], ReconOutput, Optional[Upload], Optional[Upload]]:
    """
    Executes a reconciliation run for (company_id, period).
    If dry_run=True (R40), no ReconRun or ReconResult rows are written.
    """
    period_norm = date(period.year, period.month, 1)
    started_at = utc_now()

    # Load company & settings
    comp_res = await db.execute(select(Company).where(Company.id == company_id))
    company = comp_res.scalar_one_or_none()
    if company is None:
        raise NotFoundError("Company not found")

    comp_settings = CompanySettings.model_validate(company.settings or {})
    recon_cfg, settings_snapshot = _build_recon_settings(
        comp_settings, use_posting_date_fallback=use_posting_date_fallback
    )

    books_upload = await _resolve_upload(db, company_id, "books", period_norm, books_upload_id)
    gstr2b_upload = await _resolve_upload(db, company_id, "gstr2b", period_norm, gstr2b_upload_id)

    if books_upload is None and gstr2b_upload is None:
        raise ValidationError("No parsed Books or GSTR-2B uploads found for the selected period.")

    # Load Books invoices
    books_db_rows: List[BooksInvoice] = []
    if books_upload is not None:
        b_res = await db.execute(
            select(BooksInvoice)
            .where(
                BooksInvoice.company_id == company_id,
                BooksInvoice.upload_id == books_upload.id,
            )
            .order_by(BooksInvoice.row_number)
        )
        books_db_rows = list(b_res.scalars().all())

    # Load GSTR-2B invoices
    g2b_db_rows: List[Gstr2bInvoice] = []
    if gstr2b_upload is not None:
        g_res = await db.execute(
            select(Gstr2bInvoice)
            .where(
                Gstr2bInvoice.company_id == company_id,
                Gstr2bInvoice.upload_id == gstr2b_upload.id,
            )
            .order_by(Gstr2bInvoice.row_number)
        )
        g2b_db_rows = list(g_res.scalars().all())

    # Load look-back GSTR-2B invoices for prior N months (R16)
    lookback_start = _subtract_months(period_norm, recon_cfg.look_back_window_months)
    lb_uploads_res = await db.execute(
        select(Upload.id).where(
            Upload.company_id == company_id,
            Upload.kind == "gstr2b",
            Upload.status == "parsed",
            Upload.period >= lookback_start,
            Upload.period < period_norm,
        )
    )
    lb_upload_ids = [row[0] for row in lb_uploads_res.all()]
    lb_db_rows: List[Gstr2bInvoice] = []
    if lb_upload_ids:
        lb_res = await db.execute(
            select(Gstr2bInvoice).where(
                Gstr2bInvoice.company_id == company_id,
                Gstr2bInvoice.upload_id.in_(lb_upload_ids),
            )
        )
        lb_db_rows = list(lb_res.scalars().all())

    # Load vendors
    v_res = await db.execute(select(Vendor).where(Vendor.company_id == company_id))
    vendor_infos: List[VendorInfo] = [
        VendorInfo(
            gstin=v.gstin,
            pan=v.pan,
            status=v.status,  # type: ignore[arg-type]
            filing_frequency=v.filing_frequency,  # type: ignore[arg-type]
            is_sensitive=v.is_sensitive,
        )
        for v in v_res.scalars().all()
    ]

    # Map DB rows -> pure core rows & build stable key lookup
    core_books: List[BooksRow] = []
    books_id_by_stable_key: Dict[str, str] = {}
    for b in books_db_rows:
        bid_str = str(b.id)
        s_key = make_stable_invoice_key(b.gstin, b.inv_no_norm, b.fy)
        books_id_by_stable_key[s_key] = bid_str
        books_id_by_stable_key[bid_str] = bid_str
        core_books.append(
            BooksRow(
                id=bid_str,
                gstin=b.gstin,
                pan=b.pan,
                inv_no_raw=b.inv_no_raw,
                inv_no_norm=b.inv_no_norm,
                inv_no_core=b.inv_no_core,
                inv_date=b.inv_date,
                posting_date=b.posting_date,
                fy=b.fy,
                taxable=b.taxable,
                igst=b.igst,
                cgst=b.cgst,
                sgst=b.sgst,
                cess=b.cess,
                total=b.total,
                doc_type=b.doc_type,  # type: ignore[arg-type]
                voucher_no=b.voucher_no,
                paid_date=b.paid_date,
                period=period_norm,
                flags=tuple(b.flags or ()),
            )
        )

    core_2b: List[Gstr2bRow] = []
    g2b_id_by_stable_key: Dict[str, str] = {}
    for g in g2b_db_rows:
        gid_str = str(g.id)
        s_key = make_stable_invoice_key(g.gstin, g.inv_no_norm, g.fy)
        g2b_id_by_stable_key[s_key] = gid_str
        g2b_id_by_stable_key[gid_str] = gid_str
        core_2b.append(
            Gstr2bRow(
                id=gid_str,
                gstin=g.gstin,
                pan=g.pan,
                inv_no_raw=g.inv_no_raw,
                inv_no_norm=g.inv_no_norm,
                inv_no_core=g.inv_no_core,
                inv_date=g.inv_date,
                fy=g.fy,
                taxable=g.taxable,
                igst=g.igst,
                cgst=g.cgst,
                sgst=g.sgst,
                cess=g.cess,
                total=g.total,
                doc_type=g.doc_type,  # type: ignore[arg-type]
                source_section=g.source_section,
                period=period_norm,
                supplier_filing_date=g.supplier_filing_date,
                itc_available=g.itc_available,
                itc_reason=g.itc_reason,
                pos=g.pos,
                reverse_charge=g.reverse_charge,
                original_ref=g.original_ref,
                flags=tuple(g.flags or ()),
            )
        )

    core_lookback: List[Gstr2bRow] = [
        Gstr2bRow(
            id=str(lg.id),
            gstin=lg.gstin,
            pan=lg.pan,
            inv_no_raw=lg.inv_no_raw,
            inv_no_norm=lg.inv_no_norm,
            inv_no_core=lg.inv_no_core,
            inv_date=lg.inv_date,
            fy=lg.fy,
            taxable=lg.taxable,
            igst=lg.igst,
            cgst=lg.cgst,
            sgst=lg.sgst,
            cess=lg.cess,
            total=lg.total,
            doc_type=lg.doc_type,  # type: ignore[arg-type]
            source_section=lg.source_section,
            itc_available=lg.itc_available,
            itc_reason=lg.itc_reason,
            pos=lg.pos,
            reverse_charge=lg.reverse_charge,
            original_ref=lg.original_ref,
        )
        for lg in lb_db_rows
    ]

    # Load persisted human decisions (R33) and resolve keys to current invoice IDs
    dec_res = await db.execute(select(ReconDecision).where(ReconDecision.company_id == company_id))
    core_decisions: List[ReconDecisionInput] = []
    for d in dec_res.scalars().all():
        b_resolved = books_id_by_stable_key.get(d.books_key) if d.books_key else None
        g_resolved = g2b_id_by_stable_key.get(d.gstr2b_key) if d.gstr2b_key else None
        if b_resolved is not None or g_resolved is not None:
            core_decisions.append(
                ReconDecisionInput(
                    books_key=b_resolved,
                    gstr2b_key=g_resolved,
                    decision=d.decision,  # type: ignore[arg-type]
                    reason=d.reason or "",
                )
            )

    # Run pure reconciliation core
    output = reconcile(
        books=core_books,
        gstr2b=core_2b,
        period=period_norm,
        vendors=vendor_infos,
        settings=recon_cfg,
        decisions=core_decisions,
        lookback_gstr2b=core_lookback,
        dry_run=dry_run,
    )

    if dry_run:
        return None, output, books_upload, gstr2b_upload

    finished_at = utc_now()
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

    run_obj = ReconRun(
        company_id=company_id,
        period=period_norm,
        books_upload_id=books_upload.id if books_upload else None,
        gstr2b_upload_id=gstr2b_upload.id if gstr2b_upload else None,
        settings_snapshot=settings_snapshot,
        status="completed",
        summary=summary_dict,
        started_at=started_at,
        finished_at=finished_at,
        triggered_by=triggered_by,
    )
    db.add(run_obj)
    await db.flush()

    result_models: List[ReconResult] = []
    for rec in output.results:
        diff_payload = dict(rec.diff)
        if rec.paired_books_ids:
            diff_payload["paired_books_ids"] = list(rec.paired_books_ids)
        if rec.paired_gstr2b_ids:
            diff_payload["paired_gstr2b_ids"] = list(rec.paired_gstr2b_ids)
        if rec.itc_at_risk > Decimal("0.00"):
            diff_payload["itc_at_risk"] = str(rec.itc_at_risk)
        if rec.itc_deadline is not None:
            diff_payload["itc_deadline"] = rec.itc_deadline.isoformat()
        if rec.payment_180_flag:
            diff_payload["payment_180_flag"] = rec.payment_180_flag

        rev_status = "pending" if rec.category in ("probable", "mismatch") else "none"
        if "human_decision" in rec.reasons:
            rev_status = "confirmed"

        result_models.append(
            ReconResult(
                run_id=run_obj.id,
                books_invoice_id=uuid.UUID(rec.books_invoice_id) if rec.books_invoice_id else None,
                gstr2b_invoice_id=uuid.UUID(rec.gstr2b_invoice_id)
                if rec.gstr2b_invoice_id
                else None,
                category=rec.category,
                reasons=list(rec.reasons),
                score=rec.score,
                pass_no=rec.pass_no,
                diff=diff_payload or None,
                review_status=rev_status,
            )
        )

    db.add_all(result_models)

    await record_audit_log(
        session=db,
        company_id=company_id,
        actor_id=triggered_by,
        action="recon.run.completed",
        entity_type="recon_run",
        entity_id=run_obj.id,
        after=summary_dict,
    )
    await db.commit()
    await db.refresh(run_obj)

    return run_obj, output, books_upload, gstr2b_upload
