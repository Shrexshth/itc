"""
Uploads, Parsers, Ingestion, and Presets Router.
Implements U01 to U15 and connects to pure parsers and models.
"""

import hashlib
import io
import os
import uuid
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import utc_now
from app.core.deps import get_db, require_permission_dep
from app.core.errors import ConflictError, NotFoundError, ValidationError
from app.core.tenancy import TenantContext
from app.db.models import BooksInvoice, Gstr2bInvoice, MappingPreset, Upload
from app.schemas.uploads import (
    MappingPresetCreate,
    MappingPresetOut,
    UploadOut,
    UploadParseCommitIn,
    UploadParseCommitOut,
    UploadPreviewOut,
    UploadRowErrorOut,
)
from app.services.audit import record_audit_log
from app.services.recon.normalise import sanitize_export_cell
from app.services.uploads.parsers.books_parser import (
    parse_books_csv,
    parse_books_excel,
    process_books_rows,
)
from app.services.uploads.parsers.gstr2b_parser import (
    parse_gstr2b_excel,
    parse_gstr2b_json,
)
from app.services.uploads.security import SecurityError, verify_file_security

router = APIRouter(prefix="/uploads", tags=["uploads"])

STORAGE_ROOT = Path(os.environ.get("STORAGE_DIR", "/tmp/7teen_storage"))


def get_upload_path(company_id: uuid.UUID, upload_id: uuid.UUID, filename: str) -> Path:
    dir_path = STORAGE_ROOT / str(company_id)
    dir_path.mkdir(parents=True, exist_ok=True)
    # Sanitize filename
    clean_name = Path(filename).name
    return dir_path / f"{upload_id}_{clean_name}"


# ------------------------------------------------------------------------------
# Upload & Versioning Endpoints (U01, U02, U08)
# ------------------------------------------------------------------------------


@router.post("", response_model=UploadOut, status_code=status.HTTP_201_CREATED)
async def create_upload(
    kind: str = Form(..., description="'books' or 'gstr2b'"),
    period: str = Form(..., description="First of month date, e.g. '2024-05-01'"),
    file: UploadFile = File(...),
    tenant_ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> UploadOut:
    """
    Upload a books or GSTR-2B file.
    Enforces:
    - U08: Rejection of macro files (.xlsm), encrypted files, size limits.
    - U01: SHA256 duplicate rejection (same file, kind, period for company).
    - U02: Versioning for corrected files of the same period (supersedes old).
    """
    clean_kind = kind.lower().strip()
    if clean_kind not in ("books", "gstr2b"):
        raise ValidationError(f"Invalid upload kind '{kind}'; must be 'books' or 'gstr2b'")

    try:
        raw_period = date.fromisoformat(period.strip())
        norm_period = date(raw_period.year, raw_period.month, 1)
    except Exception as e:
        raise ValidationError(f"Invalid period format: '{period}'. Use 'YYYY-MM-01'.") from e

    content = await file.read()
    if not content:
        raise ValidationError("Uploaded file is empty")

    filename = file.filename or "upload"
    if clean_kind == "gstr2b" and filename.lower().endswith(".csv"):
        raise ValidationError(
            "GSTR-2B uploads must be GSTN Portal JSON (.json) or Excel (.xlsx). For CSV files, select Tally Purchase Register."
        )

    # U08: Security verification
    try:
        verify_file_security(filename, content)
    except SecurityError as e:
        raise ValidationError(e.message) from e

    # Calculate SHA256
    file_sha256 = hashlib.sha256(content).hexdigest()

    # U01: Check for exact same file uploaded twice for this company, kind, and period
    dup_check = await db.execute(
        select(Upload).where(
            Upload.company_id == tenant_ctx.company_id,
            Upload.kind == clean_kind,
            Upload.period == norm_period,
            Upload.sha256 == file_sha256,
        )
    )
    existing_dup = dup_check.scalar_one_or_none()
    if existing_dup:
        raise ConflictError(
            f"Duplicate file: exactly the same file was already uploaded for this period on {existing_dup.created_at.strftime('%Y-%m-%d %H:%M UTC')}",
            details={"existing_upload_id": str(existing_dup.id)},
        )

    # U02: Check for existing active upload for this kind and period (versioning)
    active_res = await db.execute(
        select(Upload)
        .where(
            Upload.company_id == tenant_ctx.company_id,
            Upload.kind == clean_kind,
            Upload.period == norm_period,
            Upload.status.in_(["uploaded", "mapped", "validated", "parsing", "parsed"]),
        )
        .order_by(desc(Upload.version))
    )
    prev_upload = active_res.scalars().first()

    upload_id = uuid.uuid4()
    storage_path = get_upload_path(tenant_ctx.company_id, upload_id, filename)
    with open(storage_path, "wb") as f:
        f.write(content)

    new_version = 1
    supersedes_id = None
    if prev_upload:
        new_version = prev_upload.version + 1
        supersedes_id = prev_upload.id
        # Mark previous upload as superseded
        prev_upload.status = "superseded"
        prev_upload.updated_at = utc_now()

    # Detect source format
    source_format = "csv"
    if filename.lower().endswith(".json"):
        source_format = "json"
    elif filename.lower().endswith(".xlsx") or filename.lower().endswith(".xls"):
        source_format = "excel"

    upload = Upload(
        id=upload_id,
        company_id=tenant_ctx.company_id,
        kind=clean_kind,
        period=norm_period,
        source_format=source_format,
        file_path=str(storage_path),
        sha256=file_sha256,
        size_bytes=len(content),
        status="uploaded",
        version=new_version,
        supersedes_upload_id=supersedes_id,
        uploaded_by=tenant_ctx.user_id,
    )
    db.add(upload)

    await record_audit_log(
        session=db,
        company_id=tenant_ctx.company_id,
        actor_id=tenant_ctx.user_id,
        action="upload",
        entity_type="upload",
        entity_id=upload.id,
        after={
            "kind": upload.kind,
            "period": str(upload.period),
            "version": upload.version,
            "filename": filename,
            "sha256": upload.sha256,
            "size_bytes": upload.size_bytes,
        },
    )
    await db.commit()

    return UploadOut.model_validate(upload)


@router.get("", response_model=List[UploadOut])
async def list_uploads(
    kind: Optional[str] = Query(None, description="Filter by 'books' or 'gstr2b'"),
    period: Optional[str] = Query(None, description="Filter by period 'YYYY-MM-01'"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    tenant_ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> List[UploadOut]:
    """List uploads for current company with versions and status."""
    query = select(Upload).where(Upload.company_id == tenant_ctx.company_id)
    if kind:
        query = query.where(Upload.kind == kind.lower().strip())
    if period:
        try:
            p_date = date.fromisoformat(period.strip())
            query = query.where(Upload.period == date(p_date.year, p_date.month, 1))
        except ValueError:
            pass

    query = query.order_by(desc(Upload.period), desc(Upload.version), desc(Upload.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)

    res = await db.execute(query)
    uploads = res.scalars().all()
    return [UploadOut.model_validate(u) for u in uploads]


@router.get("/{upload_id}", response_model=UploadOut)
async def get_upload(
    upload_id: uuid.UUID,
    tenant_ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> UploadOut:
    """Get single upload detail."""
    res = await db.execute(
        select(Upload).where(
            Upload.id == upload_id,
            Upload.company_id == tenant_ctx.company_id,
        )
    )
    upload = res.scalar_one_or_none()
    if not upload:
        raise NotFoundError("Upload not found")
    return UploadOut.model_validate(upload)


# ------------------------------------------------------------------------------
# Preview Endpoint (U03, U04, U05, U06, U07, U09, U10, U11, U12)
# ------------------------------------------------------------------------------


@router.get("/{upload_id}/preview", response_model=UploadPreviewOut)
async def preview_upload(
    upload_id: uuid.UUID,
    sheet_name: Optional[str] = Query(None, description="Target Excel sheet"),
    aggregate_vouchers: bool = Query(True, description="Aggregate lines by voucher (U10)"),
    tenant_ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> UploadPreviewOut:
    """
    Parse uploaded file and generate validation preview (first 20 rows, errors, period match).
    """
    res = await db.execute(
        select(Upload).where(
            Upload.id == upload_id,
            Upload.company_id == tenant_ctx.company_id,
        )
    )
    upload = res.scalar_one_or_none()
    if not upload:
        raise NotFoundError("Upload not found")

    file_path = Path(upload.file_path)
    if not file_path.exists():
        raise NotFoundError("Upload file not found in storage")

    with open(file_path, "rb") as f:
        content = f.read()

    errors_out: List[UploadRowErrorOut] = []
    preview_rows: List[Dict[str, Any]] = []
    available_sheets: List[str] = []
    detected_sheet: Optional[str] = None
    detected_period: Optional[date] = None
    missing_gstin_count = 0
    voucher_aggregated_count = 0
    total_rows = 0
    valid_count = 0

    if upload.kind == "books":
        if upload.source_format == "excel":
            headers, data_rows, h_idx, mapping, det_sheet, sheets = parse_books_excel(
                content, sheet_name=sheet_name
            )
            available_sheets = sheets
            detected_sheet = det_sheet
        else:
            headers, data_rows, h_idx, mapping = parse_books_csv(content)

        parsed = process_books_rows(
            data_rows, mapping, start_row_num=h_idx + 2, aggregate_vouchers=aggregate_vouchers
        )
        total_rows = parsed.total_raw_rows
        valid_count = parsed.valid_rows_count
        missing_gstin_count = parsed.missing_gstin_count
        voucher_aggregated_count = parsed.voucher_aggregated_count
        detected_period = parsed.detected_period
        preview_rows = parsed.preview_rows
        errors_out = [
            UploadRowErrorOut(
                row_number=e.row_number,
                column=e.column,
                message=e.message,
                raw_value=e.raw_value,
            )
            for e in parsed.errors[:50]
        ]
    else:  # gstr2b
        if upload.source_format == "json":
            g_parsed = parse_gstr2b_json(content)
        else:
            g_parsed = parse_gstr2b_excel(content)

        total_rows = g_parsed.total_invoices
        valid_count = g_parsed.valid_rows_count
        detected_period = g_parsed.detected_period
        preview_rows = g_parsed.preview_rows
        errors_out = [
            UploadRowErrorOut(
                row_number=e.row_number,
                column=e.column,
                message=e.message,
                raw_value=e.raw_value,
            )
            for e in g_parsed.errors[:50]
        ]

    # U03: Period match check
    period_matches = True
    mismatch_msg = None
    if detected_period and detected_period != upload.period:
        period_matches = False
        sel_str = upload.period.strftime("%B %Y")
        det_str = detected_period.strftime("%B %Y")
        mismatch_msg = (
            f"Selected period ({sel_str}) does not match invoices found in this file ({det_str})."
        )

    return UploadPreviewOut(
        upload_id=upload.id,
        kind=upload.kind,
        period=upload.period,
        detected_period=detected_period,
        period_matches=period_matches,
        period_mismatch_message=mismatch_msg,
        total_rows=total_rows,
        valid_rows_count=valid_count,
        error_rows_count=len(errors_out),
        missing_gstin_count=missing_gstin_count,
        voucher_aggregated_count=voucher_aggregated_count,
        available_sheets=available_sheets,
        detected_sheet=detected_sheet,
        preview_rows=preview_rows,
        errors=errors_out,
    )


# ------------------------------------------------------------------------------
# Parse & Commit Endpoint (U13, U14)
# ------------------------------------------------------------------------------


@router.post("/{upload_id}/parse", response_model=UploadParseCommitOut)
async def parse_and_commit_upload(
    upload_id: uuid.UUID,
    payload: UploadParseCommitIn = UploadParseCommitIn(),
    tenant_ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> UploadParseCommitOut:
    """
    Parse upload and commit rows to books_invoices or gstr2b_invoices.
    U14: Atomic commit. If parser fails, upload is marked failed and no partial rows persist.
    """
    res = await db.execute(
        select(Upload).where(
            Upload.id == upload_id,
            Upload.company_id == tenant_ctx.company_id,
        )
    )
    upload = res.scalar_one_or_none()
    if not upload:
        raise NotFoundError("Upload not found")

    file_path = Path(upload.file_path)
    if not file_path.exists():
        raise NotFoundError("File not found on server")

    with open(file_path, "rb") as f:
        content = f.read()

    upload.status = "parsing"
    upload.updated_at = utc_now()
    await db.flush()

    try:
        if upload.kind == "books":
            if upload.source_format == "excel":
                headers, data_rows, h_idx, mapping, _, _ = parse_books_excel(
                    content,
                    sheet_name=payload.sheet_name,
                    custom_mapping=payload.custom_mapping,
                )
            else:
                headers, data_rows, h_idx, mapping = parse_books_csv(
                    content, custom_mapping=payload.custom_mapping
                )

            books_result = process_books_rows(
                data_rows,
                mapping,
                start_row_num=h_idx + 2,
                aggregate_vouchers=payload.aggregate_vouchers,
            )

            # Insert BooksInvoice records
            for b_row in books_result.rows:
                inv = BooksInvoice(
                    company_id=tenant_ctx.company_id,
                    upload_id=upload.id,
                    gstin=b_row.gstin,
                    pan=b_row.pan,
                    voucher_no=b_row.voucher_no,
                    inv_no_raw=b_row.inv_no_raw,
                    inv_no_norm=b_row.inv_no_norm,
                    inv_no_core=b_row.inv_no_core,
                    inv_date=b_row.inv_date,
                    posting_date=b_row.posting_date,
                    fy=b_row.fy,
                    taxable=b_row.taxable,
                    igst=b_row.igst,
                    cgst=b_row.cgst,
                    sgst=b_row.sgst,
                    cess=b_row.cess,
                    total=b_row.total,
                    doc_type=b_row.doc_type,
                    flags=b_row.flags,
                    row_number=b_row.row_number,
                    raw={"source": "books_upload"},
                )
                db.add(inv)

            valid_count = books_result.valid_rows_count
            error_count = books_result.error_rows_count
            row_count = books_result.valid_rows_count
            error_summary = {
                "errors_count": error_count,
                "missing_gstin_count": books_result.missing_gstin_count,
                "voucher_aggregated_count": books_result.voucher_aggregated_count,
            }

        else:  # gstr2b
            if upload.source_format == "json":
                g_result = parse_gstr2b_json(content)
            else:
                g_result = parse_gstr2b_excel(content)

            for g_row in g_result.rows:
                inv_2b = Gstr2bInvoice(
                    company_id=tenant_ctx.company_id,
                    upload_id=upload.id,
                    gstin=g_row.gstin,
                    pan=g_row.pan,
                    inv_no_raw=g_row.inv_no_raw,
                    inv_no_norm=g_row.inv_no_norm,
                    inv_no_core=g_row.inv_no_core,
                    inv_date=g_row.inv_date,
                    posting_date=g_row.posting_date,
                    fy=g_row.fy,
                    taxable=g_row.taxable,
                    igst=g_row.igst,
                    cgst=g_row.cgst,
                    sgst=g_row.sgst,
                    cess=g_row.cess,
                    total=g_row.total,
                    doc_type=g_row.doc_type,
                    flags=g_row.flags,
                    source_section=g_row.source_section,
                    itc_available=g_row.itc_available,
                    itc_reason=g_row.itc_reason,
                    pos=g_row.pos,
                    reverse_charge=g_row.reverse_charge,
                    row_number=g_row.row_number,
                    raw=g_row.raw,
                )
                db.add(inv_2b)

            valid_count = g_result.valid_rows_count
            error_count = g_result.error_rows_count
            row_count = g_result.valid_rows_count
            error_summary = {"errors_count": error_count}

        upload.status = "parsed"
        upload.row_count = row_count
        upload.error_summary = error_summary
        upload.updated_at = utc_now()

        await record_audit_log(
            session=db,
            company_id=tenant_ctx.company_id,
            actor_id=tenant_ctx.user_id,
            action="parse_commit",
            entity_type="upload",
            entity_id=upload.id,
            after={
                "row_count": row_count,
                "valid_count": valid_count,
                "error_count": error_count,
            },
        )
        await db.commit()

        return UploadParseCommitOut(
            upload_id=upload.id,
            status="parsed",
            row_count=row_count,
            valid_count=valid_count,
            error_count=error_count,
            message=f"Successfully ingested {valid_count} invoices.",
        )

    except Exception as e:
        # U14: Fail job atomically, log reason, no partial rows
        await db.rollback()
        # Re-fetch upload to mark failed
        fresh_res = await db.execute(
            select(Upload).where(
                Upload.id == upload_id,
                Upload.company_id == tenant_ctx.company_id,
            )
        )
        failed_upload = fresh_res.scalar_one_or_none()
        if failed_upload:
            failed_upload.status = "failed"
            failed_upload.error_summary = {"error": str(e)}
            failed_upload.updated_at = utc_now()
            await db.commit()

        raise ValidationError(f"Parsing failed: {str(e)}") from e


# ------------------------------------------------------------------------------
# Export Error Report (U15 Injection Protection)
# ------------------------------------------------------------------------------


@router.get("/{upload_id}/errors")
async def download_upload_errors(
    upload_id: uuid.UUID,
    tenant_ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Download error CSV with U15 injection protection."""
    res = await db.execute(
        select(Upload).where(
            Upload.id == upload_id,
            Upload.company_id == tenant_ctx.company_id,
        )
    )
    upload = res.scalar_one_or_none()
    if not upload:
        raise NotFoundError("Upload not found")

    file_path = Path(upload.file_path)
    if not file_path.exists():
        raise NotFoundError("File not found on server")

    with open(file_path, "rb") as f:
        content = f.read()

    errors_list: List[Any] = []
    if upload.kind == "books":
        if upload.source_format == "excel":
            _, data_rows, h_idx, mapping, _, _ = parse_books_excel(content)
        else:
            _, data_rows, h_idx, mapping = parse_books_csv(content)
        parsed = process_books_rows(data_rows, mapping, start_row_num=h_idx + 2)
        errors_list = parsed.errors
    else:
        if upload.source_format == "json":
            g_parsed = parse_gstr2b_json(content)
        else:
            g_parsed = parse_gstr2b_excel(content)
        errors_list = g_parsed.errors

    import csv

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Row Number", "Column", "Message", "Raw Value"])

    for err in errors_list:
        writer.writerow(
            [
                err.row_number,
                sanitize_export_cell(err.column),
                sanitize_export_cell(err.message),
                sanitize_export_cell(err.raw_value or ""),
            ]
        )

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="upload_{str(upload.id)[:8]}_errors.csv"'
        },
    )


# ------------------------------------------------------------------------------
# Mapping Presets
# ------------------------------------------------------------------------------


@router.get("/presets", response_model=List[MappingPresetOut])
async def list_presets(
    kind: Optional[str] = Query(None),
    tenant_ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> List[MappingPresetOut]:
    """List column mapping presets."""
    q = select(MappingPreset).where(MappingPreset.company_id == tenant_ctx.company_id)
    if kind:
        q = q.where(MappingPreset.kind == kind)
    res = await db.execute(q)
    return [MappingPresetOut.model_validate(p) for p in res.scalars().all()]


@router.post("/presets", response_model=MappingPresetOut, status_code=status.HTTP_201_CREATED)
async def create_preset(
    payload: MappingPresetCreate,
    tenant_ctx: TenantContext = Depends(require_permission_dep("uploads_reconcile")),
    db: AsyncSession = Depends(get_db),
) -> MappingPresetOut:
    """Save column mapping preset."""
    preset = MappingPreset(
        company_id=tenant_ctx.company_id,
        kind=payload.kind,
        name=payload.name,
        mapping=payload.mapping,
        header_signature=payload.header_signature,
        created_by=tenant_ctx.user_id,
    )
    db.add(preset)
    await db.commit()
    return MappingPresetOut.model_validate(preset)
