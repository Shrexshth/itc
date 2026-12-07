"""
Core normalisation utilities per Section 8.1 and Section 3 (R01, R35, U05, U06, U15).
Pure functions with zero I/O imports. Strictly typed.
"""

import re
from typing import Any, Optional, Tuple

from app.services.recon.core.dates import financial_year, parse_date
from app.services.recon.core.money import parse_money

# Realistic Indian Financial Year tokens:
# - Explicit FY prefix: FY2425, FY2024-25, FY24-25
# - 4-digit year + 2/4-digit next year: 2023-24, 2024-25, 2024-2025, 202425
# - Separated 2-digit FY: 23-24, 24/25 (must have separator)
# - Consecutive 2-digit FY years without separator (e.g. 2223, 2324, 2425, 2526)
FY_TOKEN_REGEX = re.compile(
    r"(?:"
    r"FY(?:20\d{2}[-/]?\d{2,4}|\d{2}[-/]?\d{2})"
    r"|20\d{2}[-/]?(?:20)?\d{2}"
    r"|\d{2}[-/]\d{2}"
    r"|(?:1[7-9]|2[0-9])(?:1[8-9]|2[0-9]|30)"
    r")",
    re.IGNORECASE,
)

# Restrict unseparated 4-digit check to actual consecutive year pairs (e.g. 2324, 2425)
_VALID_UNSEPARATED_FYS = {f"{y}{y + 1}" for y in range(15, 35)}

PREFIX_TOKEN_REGEX = re.compile(
    r"^(?:TAXINV|INV|BILL|TI|GST)[-_/]*",
    re.IGNORECASE,
)

SUFFIX_TOKEN_REGEX = re.compile(
    r"[-_/]*(?:TAXINV|INV|BILL|TI|GST)$",
    re.IGNORECASE,
)


def _strip_fy_tokens(text: str) -> str:
    """Removes financial year tokens without corrupting zero-padded invoice numbers."""
    # First remove explicit FY..., 20XX-XX, XX-XX, XX/XX
    s = re.sub(r"FY(?:20\d{2}[-/]?\d{2,4}|\d{2}[-/]?\d{2})", "", text, flags=re.IGNORECASE)
    s = re.sub(r"20\d{2}[-/]?(?:20)?\d{2}", "", s)
    s = re.sub(r"(?<![0-9])\d{2}[-/]\d{2}(?![0-9])", "", s)
    # Remove known consecutive 4-digit FYs like 2324, 2425, 2526 when not part of a longer zero-padded run
    for fy_tok in _VALID_UNSEPARATED_FYS:
        if fy_tok in s:
            s = re.sub(rf"(?<![0-9]){fy_tok}(?![0-9])", "", s)
            # Also handle when glued to prefix/number like INV242500101 -> INV00101
            s = re.sub(rf"(?<=[A-Z]){fy_tok}(?=[0-9])", "", s)
    return s


def normalise_invoice_no(raw: Optional[str]) -> Tuple[str, str]:
    """
    Normalise invoice numbers per Section 8.1 (R01, R35):
    - norm: trim, uppercase, remove every character except A-Z and 0-9.
            strip leading zeros from a leading numeric run (INV/00123 -> INV00123, 000123 -> 123).
    - core: norm with financial-year tokens removed and leading/trailing common prefix/suffix removed.
    """
    if not raw or not str(raw).strip():
        return "", ""

    text = str(raw).strip().upper()
    cleaned = re.sub(r"[^A-Z0-9]+", "", text)
    if not cleaned:
        return "", ""

    if cleaned.isdigit():
        norm = cleaned.lstrip("0") or "0"
    else:
        leading_numeric = re.match(r"^0+([0-9].*)$", cleaned)
        if leading_numeric and leading_numeric.group(1).isdigit():
            norm = leading_numeric.group(1)
        else:
            norm = cleaned

    core_base = _strip_fy_tokens(text)
    core = re.sub(r"[^A-Z0-9]+", "", core_base)
    core = PREFIX_TOKEN_REGEX.sub("", core)
    core = SUFFIX_TOKEN_REGEX.sub("", core)
    core = re.sub(r"[^A-Z0-9]+", "", core)

    if core.isdigit():
        core = core.lstrip("0") or "0"

    if not core:
        core = norm

    return norm, core


def is_valid_invoice_no(raw: Optional[str]) -> bool:
    """Returns False if invoice number is empty or contains only separators (R35)."""
    norm, _ = normalise_invoice_no(raw)
    return bool(norm)


def sanitize_export_cell(value: Any) -> str:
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


__all__ = [
    "normalise_invoice_no",
    "is_valid_invoice_no",
    "parse_money",
    "parse_date",
    "financial_year",
    "sanitize_export_cell",
]
