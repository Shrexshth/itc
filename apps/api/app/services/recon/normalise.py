"""
Core normalisation utilities per Section 8.1 and Section 3 (U05, U06, U15).
Pure functions with zero I/O imports.
"""

import re
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any, Optional, Tuple

# ==============================================================================
# 1. Invoice Number Normalisation (Section 8.1, R01)
# ==============================================================================

# Common FY tokens: 2024-25, 2024-2025, 24-25, 2425, FY2425, FY24-25, etc.
FY_TOKEN_REGEX = re.compile(
    r"(?:FY)?(?:20\d{2}[-/]?\d{2,4}|\d{2}[-/]?\d{2})",
    re.IGNORECASE,
)

# Common leading/trailing prefix/suffix tokens: INV, BILL, TI, GST, TAXINV
PREFIX_TOKEN_REGEX = re.compile(
    r"^(?:TAXINV|INV|BILL|TI|GST)[-_/]*",
    re.IGNORECASE,
)
SUFFIX_TOKEN_REGEX = re.compile(
    r"[-_/]*(?:TAXINV|INV|BILL|TI|GST)$",
    re.IGNORECASE,
)


def normalise_invoice_no(raw: Optional[str]) -> Tuple[str, str]:
    """
    Normalise invoice numbers per Section 8.1:
    - norm: trim, uppercase, remove every character except A-Z and 0-9.
            strip leading zeros from a leading numeric run (INV/00123 -> INV00123, 000123 -> 123).
    - core: norm with financial-year tokens removed and leading/trailing common prefix/suffix removed.
    """
    if not raw or not str(raw).strip():
        return "", ""

    text = str(raw).strip().upper()

    # If the invoice number is entirely numeric with leading zeros (e.g. "000123" or "00123")
    # strip the leading zeros:
    cleaned = re.sub(r"[^A-Z0-9]+", "", text)
    if cleaned.isdigit():
        norm = cleaned.lstrip("0") or "0"
    else:
        # If it starts with leading zeros followed by characters, or characters followed by zeros:
        # Per spec: "strip leading zeros from a leading numeric run (so INV/00123 becomes INV00123, and 000123 becomes 123)"
        leading_numeric = re.match(r"^0+([0-9].*)$", cleaned)
        if leading_numeric and leading_numeric.group(1).isdigit():
            norm = leading_numeric.group(1)
        else:
            norm = cleaned

    # Core derivation: remove FY tokens and prefix/suffix tokens
    core = norm

    # Remove FY tokens
    core = FY_TOKEN_REGEX.sub("", core)

    # Remove common prefix/suffix
    core = PREFIX_TOKEN_REGEX.sub("", core)
    core = SUFFIX_TOKEN_REGEX.sub("", core)

    # Clean non-alphanumeric remnants from core and strip leading zeros if numeric
    core = re.sub(r"[^A-Z0-9]+", "", core)
    if core.isdigit():
        core = core.lstrip("0") or "0"

    # If core was reduced to empty, fall back to norm
    if not core:
        core = norm

    return norm, core


# ==============================================================================
# 2. Money Parser (U06)
# ==============================================================================

MONEY_CLEAN_REGEX = re.compile(r"[₹\s,]+")


def parse_money(raw: Any) -> Decimal:
    """
    Parse monetary amounts to Decimal(14, 2) per U06:
    Handles ₹ symbol, commas, spaces, negatives in brackets (1,000.00) -> -1000.00,
    Cr / Dr suffixes: "1,000.00 Dr" -> 1000.00, "1,000.00 Cr" -> -1000.00.
    """
    if raw is None:
        raise ValueError("Amount is None")

    if isinstance(raw, (int, float)):
        return Decimal(str(raw)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    text = str(raw).strip()
    if not text:
        raise ValueError("Amount is empty")

    is_negative = False

    # Check for brackets: (1,000.50)
    if text.startswith("(") and text.endswith(")"):
        is_negative = True
        text = text[1:-1].strip()

    # Check for Cr/Dr suffix
    text_upper = text.upper()
    if text_upper.endswith("CR"):
        is_negative = True
        text = text[:-2].strip()
    elif text_upper.endswith("DR"):
        text = text[:-2].strip()

    # Remove currency symbol, commas, spaces
    cleaned = MONEY_CLEAN_REGEX.sub("", text)

    # Leading negative sign
    if cleaned.startswith("-"):
        is_negative = not is_negative
        cleaned = cleaned[1:].strip()

    try:
        val = Decimal(cleaned)
        if is_negative:
            val = -val
        return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as e:
        raise ValueError(f"Invalid monetary format: {raw}") from e


# ==============================================================================
# 3. Date Parser (U05)
# ==============================================================================

DATE_FORMATS = [
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%d.%m.%Y",
    "%d/%m/%y",
    "%d-%m-%y",
    "%d.%m.%y",
    "%d-%b-%Y",  # 15-Jan-2024
    "%d-%b-%y",  # 15-Jan-24
    "%d %b %Y",
    "%d %b %y",
    "%d-%B-%Y",  # 15-January-2024
    "%Y-%m-%d",  # ISO
    "%Y/%m/%d",
]


def parse_date(raw: Any) -> date:
    """
    Parse dates per U05:
    Prefers day-first formats (dd/mm/yyyy, dd-mm-yyyy, dd-MMM-yy).
    Also supports Excel serial numbers (e.g. 45000).
    """
    if raw is None:
        raise ValueError("Date is None")

    if isinstance(raw, datetime):
        return raw.date()

    if isinstance(raw, date):
        return raw

    # Check if Excel serial integer/float (Excel starts counting from 1899-12-30)
    if isinstance(raw, (int, float)):
        try:
            # Excel base date is 1899-12-30
            excel_base = datetime(1899, 12, 30)
            from datetime import timedelta

            return (excel_base + timedelta(days=float(raw))).date()
        except Exception as e:
            raise ValueError(f"Invalid Excel serial date: {raw}") from e

    text = str(raw).strip()
    if not text:
        raise ValueError("Date is empty")

    # If string is purely digits and between 30000 and 70000, it's likely an Excel serial stored as string
    if text.isdigit() and 30000 <= int(text) <= 70000:
        excel_base = datetime(1899, 12, 30)
        from datetime import timedelta

        return (excel_base + timedelta(days=int(text))).date()

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue

    raise ValueError(f"Unable to parse date: {raw}")


# ==============================================================================
# 4. Financial Year & Export Injection Sanitisation (Section 8.1, U15)
# ==============================================================================


def financial_year(d: date) -> str:
    """
    Compute Indian Financial Year (April to March) from date.
    Example: 2024-05-15 -> '2024-25', 2024-01-10 -> '2023-24'.
    """
    if d.month >= 4:
        start_year = d.year
        end_year = (d.year + 1) % 100
    else:
        start_year = d.year - 1
        end_year = d.year % 100

    return f"{start_year}-{end_year:02d}"


def sanitize_export_cell(value: Any) -> Any:
    """
    Export injection protection (U15):
    If cell text starts with '=', '+', '-', or '@', prefix with an apostrophe.
    """
    if value is None:
        return ""
    text = str(value)
    if text and text[0] in ("=", "+", "-", "@"):
        return f"'{text}"
    return text
