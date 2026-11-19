"""
Books & Accounting Ledger Ingestion Parser.
Implements U04, U05, U06, U07, U09, U10, U11, and Section 8.1 normalisation.
"""

import csv
import io
import re
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

import openpyxl
from pydantic import BaseModel

from app.core.gstin import extract_pan, validate_gstin
from app.services.recon.normalise import (
    financial_year,
    normalise_invoice_no,
    parse_date,
    parse_money,
)

# Aliases for books columns
BOOKS_HEADER_ALIASES = {
    "gstin": ["gstin", "gst", "gst_no", "supplier_gstin", "party_gstin", "tin"],
    "party_name": ["party_name", "vendor_name", "supplier_name", "particulars", "party"],
    "inv_no": [
        "invoice_no",
        "invoice_number",
        "inv_no",
        "bill_no",
        "ref_no",
        "doc_no",
        "voucher_ref",
    ],
    "inv_date": ["invoice_date", "inv_date", "bill_date", "date", "doc_date"],
    "posting_date": ["posting_date", "voucher_date", "entry_date", "account_date"],
    "voucher_no": ["voucher_no", "voucher_number", "vch_no", "journal_no", "entry_no"],
    "taxable": ["taxable_value", "taxable_amount", "taxable", "net_amount", "basic_amount"],
    "igst": ["igst_amount", "igst", "integrated_tax"],
    "cgst": ["cgst_amount", "cgst", "central_tax"],
    "sgst": ["sgst_amount", "sgst", "state_tax", "utgst"],
    "cess": ["cess_amount", "cess"],
    "total": ["total_amount", "total", "invoice_total", "gross_amount", "amount"],
    "doc_type": ["document_type", "doc_type", "voucher_type", "type"],
}


class BooksRowError(BaseModel):
    row_number: int
    column: str
    message: str
    raw_value: Optional[str] = None


class NormalisedBooksRow(BaseModel):
    row_number: int
    vendor_id: Optional[str] = None
    gstin: str
    pan: str
    voucher_no: Optional[str] = None
    inv_no_raw: str
    inv_no_norm: str
    inv_no_core: str
    inv_date: date
    posting_date: Optional[date] = None
    fy: str
    taxable: Decimal
    igst: Decimal
    cgst: Decimal
    sgst: Decimal
    cess: Decimal
    total: Decimal
    doc_type: str = "invoice"
    flags: List[str] = []
    raw: Dict[str, Any] = {}


class BooksParseResult(BaseModel):
    total_raw_rows: int
    valid_rows_count: int
    error_rows_count: int
    missing_gstin_count: int
    voucher_aggregated_count: int
    detected_period: Optional[date] = None
    rows: List[NormalisedBooksRow]
    errors: List[BooksRowError]
    preview_rows: List[Dict[str, Any]]
    detected_sheet: Optional[str] = None
    available_sheets: List[str] = []


def detect_csv_format(content_bytes: bytes) -> Tuple[str, str]:
    """
    Auto-detect encoding and delimiter (U09).
    Returns (encoding, delimiter).
    """
    # Detect encoding
    encoding = "utf-8"
    if content_bytes.startswith(b"\xef\xbb\xbf"):
        encoding = "utf-8-sig"
    else:
        try:
            content_bytes[:10000].decode("utf-8")
            encoding = "utf-8"
        except UnicodeDecodeError:
            encoding = "cp1252"

    sample = content_bytes[:4096].decode(encoding, errors="replace")

    # Detect delimiter
    delimiters = [",", "\t", ";", "|"]
    counts = {d: sample.count(d) for d in delimiters}
    best_delimiter = max(counts, key=lambda d: counts.get(d, 0)) if counts else ","
    if counts.get(best_delimiter, 0) == 0:
        best_delimiter = ","

    return encoding, best_delimiter


def find_header_row(rows: List[List[str]]) -> Tuple[int, Dict[str, int]]:
    """
    Auto-detect header row index within the first 25 rows (U04).
    Scans for maximum column keyword matches.
    """
    best_idx = 0
    best_matches: Dict[str, int] = {}
    max_score = 0

    for idx, row in enumerate(rows[:25]):
        cleaned_cells = [
            re.sub(r"[^a-zA-Z0-9_]+", "", str(cell).strip().lower().replace(" ", "_"))
            for cell in row
        ]
        matches: Dict[str, int] = {}
        score = 0

        for field, aliases in BOOKS_HEADER_ALIASES.items():
            for c_idx, cell in enumerate(cleaned_cells):
                if not cell:
                    continue
                if cell in aliases or any(alias in cell for alias in aliases):
                    if field not in matches:
                        matches[field] = c_idx
                        score += 2 if field in ("gstin", "inv_no", "inv_date", "total") else 1
                    break

        if score > max_score:
            max_score = score
            best_idx = idx
            best_matches = matches

    return best_idx, best_matches


def parse_books_csv(
    content_bytes: bytes,
    custom_mapping: Optional[Dict[str, int]] = None,
) -> Tuple[List[str], List[List[str]], int, Dict[str, int]]:
    """Parse CSV into rows and detect header."""
    encoding, delimiter = detect_csv_format(content_bytes)
    text = content_bytes.decode(encoding, errors="replace")
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    all_rows = [list(r) for r in reader if any(cell.strip() for cell in r)]

    if not all_rows:
        return [], [], 0, {}

    header_idx, auto_matches = find_header_row(all_rows)
    headers = all_rows[header_idx]
    data_rows = all_rows[header_idx + 1 :]
    mapping = custom_mapping or auto_matches

    return headers, data_rows, header_idx, mapping


def parse_books_excel(
    content_bytes: bytes,
    sheet_name: Optional[str] = None,
    custom_mapping: Optional[Dict[str, int]] = None,
) -> Tuple[List[str], List[List[str]], int, Dict[str, int], str, List[str]]:
    """Parse Excel using openpyxl reading computed values (U04, U07)."""
    wb = openpyxl.load_workbook(io.BytesIO(content_bytes), data_only=True)
    available_sheets = wb.sheetnames
    target_sheet = sheet_name if sheet_name in available_sheets else available_sheets[0]
    sheet = wb[target_sheet]

    all_rows = []
    for row in sheet.iter_rows(values_only=True):
        str_row = [str(cell).strip() if cell is not None else "" for cell in row]
        if any(str_row):
            all_rows.append(str_row)

    if not all_rows:
        return [], [], 0, {}, target_sheet, available_sheets

    header_idx, auto_matches = find_header_row(all_rows)
    headers = all_rows[header_idx]
    data_rows = all_rows[header_idx + 1 :]
    mapping = custom_mapping or auto_matches

    return headers, data_rows, header_idx, mapping, target_sheet, available_sheets


def process_books_rows(
    data_rows: List[List[str]],
    mapping: Dict[str, int],
    start_row_num: int = 2,
    aggregate_vouchers: bool = True,
) -> BooksParseResult:
    """
    Process, validate, normalise, and aggregate books rows.
    """
    all_errors: List[BooksRowError] = []
    raw_parsed_rows: List[Dict[str, Any]] = []
    dates: List[date] = []
    missing_gstin_count = 0

    def get_cell(row: List[str], field: str) -> str:
        idx = mapping.get(field)
        if idx is not None and idx < len(row):
            return str(row[idx]).strip()
        return ""

    for row_idx, row in enumerate(data_rows, start=start_row_num):
        row_has_error = False

        # 1. Invoice Number
        inv_no_raw = get_cell(row, "inv_no")
        if not inv_no_raw:
            # Check voucher_no fallback
            inv_no_raw = get_cell(row, "voucher_no")

        if not inv_no_raw:
            all_errors.append(
                BooksRowError(
                    row_number=row_idx,
                    column="inv_no",
                    message="Invoice number or voucher number required",
                )
            )
            row_has_error = True

        norm_inv, core_inv = normalise_invoice_no(inv_no_raw)

        # 2. Invoice Date (U05)
        raw_date = get_cell(row, "inv_date")
        if not raw_date:
            raw_date = get_cell(row, "posting_date")

        try:
            inv_date = parse_date(raw_date)
            dates.append(inv_date)
            fy = financial_year(inv_date)
        except ValueError as e:
            all_errors.append(
                BooksRowError(
                    row_number=row_idx, column="inv_date", message=str(e), raw_value=raw_date
                )
            )
            inv_date = date.today()
            fy = financial_year(inv_date)
            row_has_error = True

        # Posting date optional
        posting_date = None
        raw_post = get_cell(row, "posting_date")
        if raw_post:
            try:
                posting_date = parse_date(raw_post)
            except ValueError:
                posting_date = None

        # 3. GSTIN & PAN (U11)
        raw_gstin = get_cell(row, "gstin").upper()
        flags: List[str] = []
        if not raw_gstin:
            flags.append("missing_gstin")
            missing_gstin_count += 1
            clean_gstin = "UNREGISTERED"
            pan = ""
        else:
            clean_gstin = raw_gstin
            if not validate_gstin(clean_gstin):
                flags.append("invalid_gstin")
                pan = clean_gstin[2:12] if len(clean_gstin) >= 12 else ""
            else:
                pan = extract_pan(clean_gstin)

        # 4. Amounts (U06)
        def parse_amt(
            col_name: str, r_cells: List[Any], r_i: int, default: str = "0.00"
        ) -> Decimal:
            val_str = get_cell(r_cells, col_name) or default
            try:
                return parse_money(val_str)
            except ValueError as e:
                all_errors.append(
                    BooksRowError(
                        row_number=r_i, column=col_name, message=str(e), raw_value=val_str
                    )
                )
                nonlocal row_has_error
                row_has_error = True
                return Decimal("0.00")

        taxable = parse_amt("taxable", row, row_idx)
        igst = parse_amt("igst", row, row_idx)
        cgst = parse_amt("cgst", row, row_idx)
        sgst = parse_amt("sgst", row, row_idx)
        cess = parse_amt("cess", row, row_idx)

        total_str = get_cell(row, "total")
        total = (
            parse_amt("total", row, row_idx) if total_str else taxable + igst + cgst + sgst + cess
        )

        # Doc Type
        raw_doc_type = get_cell(row, "doc_type").lower()
        if "credit" in raw_doc_type or "cr" in raw_doc_type or total < Decimal("0.00"):
            doc_type = "credit_note"
        elif "debit" in raw_doc_type or "dr" in raw_doc_type:
            doc_type = "debit_note"
        else:
            doc_type = "invoice"

        voucher_no = get_cell(row, "voucher_no") or None

        if not row_has_error:
            raw_parsed_rows.append(
                {
                    "row_number": row_idx,
                    "gstin": clean_gstin,
                    "pan": pan,
                    "voucher_no": voucher_no,
                    "inv_no_raw": inv_no_raw,
                    "inv_no_norm": norm_inv,
                    "inv_no_core": core_inv,
                    "inv_date": inv_date,
                    "posting_date": posting_date,
                    "fy": fy,
                    "taxable": taxable,
                    "igst": igst,
                    "cgst": cgst,
                    "sgst": sgst,
                    "cess": cess,
                    "total": total,
                    "doc_type": doc_type,
                    "flags": flags,
                }
            )

    # Voucher aggregation (U10):
    # If aggregate_vouchers=True and rows share (voucher_no, gstin, inv_date), sum their line items
    voucher_aggregated_count = 0
    final_rows: List[NormalisedBooksRow] = []

    if aggregate_vouchers and any(r["voucher_no"] for r in raw_parsed_rows):
        grouped: Dict[Tuple[str, str, date], List[Dict[str, Any]]] = {}
        standalone: List[Dict[str, Any]] = []

        for r in raw_parsed_rows:
            v_no = r["voucher_no"]
            if v_no:
                key = (v_no, r["gstin"], r["inv_date"])
                grouped.setdefault(key, []).append(r)
            else:
                standalone.append(r)

        for _key, lines in grouped.items():
            if len(lines) > 1:
                voucher_aggregated_count += len(lines) - 1
                base = lines[0]
                sum_taxable = sum((line["taxable"] for line in lines), Decimal("0.00"))
                sum_igst = sum((line["igst"] for line in lines), Decimal("0.00"))
                sum_cgst = sum((line["cgst"] for line in lines), Decimal("0.00"))
                sum_sgst = sum((line["sgst"] for line in lines), Decimal("0.00"))
                sum_cess = sum((line["cess"] for line in lines), Decimal("0.00"))
                sum_total = sum((line["total"] for line in lines), Decimal("0.00"))

                final_rows.append(
                    NormalisedBooksRow(
                        row_number=base["row_number"],
                        gstin=base["gstin"],
                        pan=base["pan"],
                        voucher_no=base["voucher_no"],
                        inv_no_raw=base["inv_no_raw"],
                        inv_no_norm=base["inv_no_norm"],
                        inv_no_core=base["inv_no_core"],
                        inv_date=base["inv_date"],
                        posting_date=base["posting_date"],
                        fy=base["fy"],
                        taxable=sum_taxable,
                        igst=sum_igst,
                        cgst=sum_cgst,
                        sgst=sum_sgst,
                        cess=sum_cess,
                        total=sum_total,
                        doc_type=base["doc_type"],
                        flags=list({f for line in lines for f in line["flags"]}),
                    )
                )
            else:
                r = lines[0]
                final_rows.append(NormalisedBooksRow(**r))

        for r in standalone:
            final_rows.append(NormalisedBooksRow(**r))
    else:
        final_rows = [NormalisedBooksRow(**r) for r in raw_parsed_rows]

    # Detect period
    from app.services.uploads.period_detector import detect_file_period

    detected_period = detect_file_period(dates)

    preview = [r.model_dump() for r in final_rows[:20]]

    return BooksParseResult(
        total_raw_rows=len(data_rows),
        valid_rows_count=len(final_rows),
        error_rows_count=len(all_errors),
        missing_gstin_count=missing_gstin_count,
        voucher_aggregated_count=voucher_aggregated_count,
        detected_period=detected_period,
        rows=final_rows,
        errors=all_errors,
        preview_rows=preview,
    )
