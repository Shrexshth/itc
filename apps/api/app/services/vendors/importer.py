"""
Vendor Import Service: CSV & Excel parser, validation, duplicate detection, preview, error report, and commit.
"""

import csv
import io
import re
from typing import Any, Dict, List, Optional, Set, Tuple

import openpyxl
from pydantic import BaseModel

from app.services.common.email import validate_email_format
from app.services.common.gstin import extract_pan, validate_gstin
from app.services.common.phone import normalise_phone_in


class RowError(BaseModel):
    row_number: int
    column: str
    message: str
    raw_value: Optional[str] = None


class ParsedVendorRow(BaseModel):
    row_number: int
    name: str
    gstin: str
    pan: str
    state_code: str
    phone: Optional[str] = None
    email: Optional[str] = None
    contact_person: Optional[str] = None
    filing_frequency: str = "monthly"
    preferred_language: str = "en"
    is_sensitive: bool = False
    consent_source: str = "import"
    is_valid: bool = True
    errors: List[str] = []
    is_duplicate_in_file: bool = False
    is_existing_in_db: bool = False


class ImportPreviewResult(BaseModel):
    total_rows: int
    valid_rows_count: int
    error_rows_count: int
    duplicate_rows_count: int
    pan_groups_count: int
    preview_rows: List[Dict[str, Any]]
    errors: List[RowError]
    raw_rows: List[Dict[str, Any]]


HEADER_ALIASES = {
    "gstin": ["gstin", "gst", "gst_no", "gst_number", "gstin_number", "supplier_gstin"],
    "name": ["name", "vendor_name", "supplier_name", "company_name", "legal_name", "trade_name"],
    "phone": ["phone", "mobile", "contact_no", "contact_number", "whatsapp", "phone_number"],
    "email": ["email", "email_id", "email_address", "contact_email"],
    "contact_person": ["contact_person", "person_name", "contact_name", "name_of_contact"],
    "filing_frequency": ["filing_frequency", "frequency", "return_frequency", "qrmp"],
    "preferred_language": ["preferred_language", "language", "lang"],
    "is_sensitive": ["is_sensitive", "sensitive", "vip", "priority"],
    "consent_source": ["consent_source", "consent"],
}


def match_headers(headers: List[str]) -> Dict[str, int]:
    """Match messy header row to standard fields."""
    matched = {}
    cleaned_headers = [
        re.sub(r"[^a-zA-Z0-9_]+", "", h.strip().lower().replace(" ", "_")) for h in headers
    ]
    for field, aliases in HEADER_ALIASES.items():
        for idx, h in enumerate(cleaned_headers):
            if h in aliases or any(alias in h for alias in aliases):
                matched[field] = idx
                break
    return matched


def parse_csv_stream(content_bytes: bytes) -> Tuple[List[str], List[List[str]]]:
    """Parse CSV bytes into headers and data rows."""
    text = content_bytes.decode("utf-8-sig", errors="replace")
    reader = csv.reader(io.StringIO(text))
    rows = [r for r in reader if any(cell.strip() for cell in r)]
    if not rows:
        return [], []
    return rows[0], rows[1:]


def parse_excel_stream(content_bytes: bytes) -> Tuple[List[str], List[List[str]]]:
    """Parse Excel bytes into headers and data rows using openpyxl."""
    wb = openpyxl.load_workbook(io.BytesIO(content_bytes), data_only=True)
    sheet = wb.active
    if sheet is None:
        return [], []
    rows = []
    for row in sheet.iter_rows(values_only=True):
        str_row = [str(cell).strip() if cell is not None else "" for cell in row]
        if any(str_row):
            rows.append(str_row)
    if not rows:
        return [], []
    return rows[0], rows[1:]


def process_import_rows(
    headers: List[str],
    data_rows: List[List[str]],
    existing_gstins: Set[str],
) -> ImportPreviewResult:
    """
    Process, validate, and detect duplicates across import rows.
    """
    header_map = match_headers(headers)
    total_rows = len(data_rows)
    parsed_rows: List[ParsedVendorRow] = []
    all_errors: List[RowError] = []

    seen_gstins: Set[str] = set()
    pan_groups: Dict[str, List[str]] = {}

    for row_idx, row in enumerate(data_rows, start=2):  # row 1 is header

        def get_val(field: str, r: List[str] = row) -> str:
            col_idx = header_map.get(field)
            if col_idx is not None and col_idx < len(r):
                return str(r[col_idx]).strip()
            return ""

        row_errors: List[str] = []

        # 1. Name
        name = get_val("name")
        if not name:
            err = RowError(
                row_number=row_idx, column="name", message="Vendor name is required", raw_value=name
            )
            all_errors.append(err)
            row_errors.append(err.message)

        # 2. GSTIN
        raw_gstin = get_val("gstin").upper()
        if not raw_gstin:
            err = RowError(
                row_number=row_idx, column="gstin", message="GSTIN is required", raw_value=raw_gstin
            )
            all_errors.append(err)
            row_errors.append(err.message)
            clean_gstin = ""
            pan = ""
            state_code = ""
        elif not validate_gstin(raw_gstin):
            err = RowError(
                row_number=row_idx,
                column="gstin",
                message="Invalid GSTIN format or checksum",
                raw_value=raw_gstin,
            )
            all_errors.append(err)
            row_errors.append(err.message)
            clean_gstin = raw_gstin
            pan = raw_gstin[2:12] if len(raw_gstin) >= 12 else ""
            state_code = raw_gstin[:2] if len(raw_gstin) >= 2 else ""
        else:
            clean_gstin = raw_gstin
            pan = extract_pan(clean_gstin)
            state_code = clean_gstin[:2]

        # 3. Duplicate checks
        is_dup_file = False
        is_existing_db = False
        if clean_gstin:
            if clean_gstin in seen_gstins:
                is_dup_file = True
                err = RowError(
                    row_number=row_idx,
                    column="gstin",
                    message="Duplicate GSTIN in import file",
                    raw_value=clean_gstin,
                )
                all_errors.append(err)
                row_errors.append(err.message)
            else:
                seen_gstins.add(clean_gstin)

            if clean_gstin in existing_gstins:
                is_existing_db = True

            if pan:
                pan_groups.setdefault(pan, []).append(clean_gstin)

        # 4. Phone
        raw_phone = get_val("phone")
        norm_phone = None
        if raw_phone:
            norm_phone, phone_valid, phone_reason = normalise_phone_in(raw_phone)
            if not phone_valid:
                err = RowError(
                    row_number=row_idx,
                    column="phone",
                    message=f"Invalid phone number: {phone_reason}",
                    raw_value=raw_phone,
                )
                all_errors.append(err)
                row_errors.append(err.message)

        # 5. Email
        raw_email = get_val("email")
        norm_email = None
        if raw_email:
            norm_email, email_valid, email_reason = validate_email_format(raw_email)
            if not email_valid:
                err = RowError(
                    row_number=row_idx,
                    column="email",
                    message=f"Invalid email: {email_reason}",
                    raw_value=raw_email,
                )
                all_errors.append(err)
                row_errors.append(err.message)

        # 6. Filing frequency
        raw_freq = get_val("filing_frequency").lower()
        filing_freq = "qrmp" if raw_freq in ("qrmp", "quarterly") else "monthly"

        # 7. Preferred language (F44)
        raw_lang = get_val("preferred_language").lower()
        if raw_lang in ("hi", "hindi"):
            preferred_language = "hi"
        elif raw_lang in ("mr", "marathi"):
            preferred_language = "mr"
        else:
            preferred_language = "en"

        # 8. Sensitive flag (F02)
        raw_sensitive = get_val("is_sensitive").lower()
        is_sensitive = raw_sensitive in ("true", "1", "yes", "y", "sensitive")

        # 9. Consent source (F33)
        consent_source = get_val("consent_source").lower() or "import"
        if consent_source not in ("import", "vendor_reply", "staff_entry", "link_page"):
            consent_source = "import"

        contact_person = get_val("contact_person") or None

        is_valid = len(row_errors) == 0

        parsed_row = ParsedVendorRow(
            row_number=row_idx,
            name=name,
            gstin=clean_gstin,
            pan=pan,
            state_code=state_code,
            phone=norm_phone or raw_phone or None,
            email=norm_email or raw_email or None,
            contact_person=contact_person,
            filing_frequency=filing_freq,
            preferred_language=preferred_language,
            is_sensitive=is_sensitive,
            consent_source=consent_source,
            is_valid=is_valid,
            errors=row_errors,
            is_duplicate_in_file=is_dup_file,
            is_existing_in_db=is_existing_db,
        )
        parsed_rows.append(parsed_row)

    valid_count = sum(1 for r in parsed_rows if r.is_valid)
    error_count = sum(1 for r in parsed_rows if not r.is_valid)
    dup_count = sum(1 for r in parsed_rows if r.is_duplicate_in_file or r.is_existing_in_db)
    pan_groups_count = sum(1 for g in pan_groups.values() if len(g) > 1)

    preview_rows = [r.model_dump() for r in parsed_rows[:20]]
    raw_rows = [r.model_dump() for r in parsed_rows]

    return ImportPreviewResult(
        total_rows=total_rows,
        valid_rows_count=valid_count,
        error_rows_count=error_count,
        duplicate_rows_count=dup_count,
        pan_groups_count=pan_groups_count,
        preview_rows=preview_rows,
        errors=all_errors,
        raw_rows=raw_rows,
    )


def generate_error_csv(errors: List[RowError], raw_rows: List[Dict[str, Any]]) -> str:
    """Generate CSV string of failed rows with error reasons."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["Row Number", "GSTIN", "Vendor Name", "Phone", "Email", "Error Column", "Error Message"]
    )
    error_map: Dict[int, List[RowError]] = {}
    for err in errors:
        error_map.setdefault(err.row_number, []).append(err)

    for row in raw_rows:
        row_num = row.get("row_number")
        if row_num in error_map:
            row_errs = error_map[row_num]
            col_str = "; ".join(e.column for e in row_errs)
            msg_str = "; ".join(e.message for e in row_errs)
            writer.writerow(
                [
                    row_num,
                    row.get("gstin", ""),
                    row.get("name", ""),
                    row.get("phone", ""),
                    row.get("email", ""),
                    col_str,
                    msg_str,
                ]
            )
    return output.getvalue()
