"""
Pure GSTIN and PAN validation utilities per Section 2 and 8.1 of MASTER.md.
Zero I/O imports. Strictly typed.
"""

import re
from typing import Optional

GSTIN_CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
GSTIN_REGEX = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$")


def compute_gstin_checksum(gstin_14: str) -> str:
    """Computes the 15th character checksum for the first 14 characters of a GSTIN."""
    if len(gstin_14) != 14:
        raise ValueError("Input to compute_gstin_checksum must be exactly 14 characters")
    total = 0
    for i in range(14):
        char = gstin_14[i].upper()
        if char not in GSTIN_CHARS:
            raise ValueError(f"Invalid character '{char}' in GSTIN")
        v = GSTIN_CHARS.index(char)
        factor = 1 if i % 2 == 0 else 2
        p = v * factor
        total += (p // 36) + (p % 36)
    check_idx = (36 - (total % 36)) % 36
    return GSTIN_CHARS[check_idx]


def validate_gstin(gstin: Optional[str]) -> bool:
    """Validates 15-character Indian GSTIN format and checksum per Section 2."""
    if not gstin:
        return False
    cleaned = gstin.upper().strip()
    if len(cleaned) != 15:
        return False
    if not GSTIN_REGEX.match(cleaned):
        return False
    if cleaned[13] != "Z":
        return False
    expected_check = compute_gstin_checksum(cleaned[:14])
    return cleaned[14] == expected_check


def pan_from_gstin(gstin: Optional[str]) -> str:
    """Extracts the 10-character PAN from characters 3 to 12 of a GSTIN."""
    if not gstin:
        return ""
    cleaned = gstin.strip().upper()
    if len(cleaned) < 12:
        return ""
    return cleaned[2:12]


def state_code_from_gstin(gstin: Optional[str]) -> str:
    """Extracts the 2-digit state code from a GSTIN."""
    if not gstin:
        return ""
    cleaned = gstin.strip().upper()
    if len(cleaned) < 2:
        return ""
    return cleaned[:2]


def is_single_char_typo(gstin_a: str, gstin_b: str) -> bool:
    """Returns True if two 15-char GSTINs differ by exactly 1 character (Case R07)."""
    a = gstin_a.strip().upper()
    b = gstin_b.strip().upper()
    if len(a) != 15 or len(b) != 15:
        return False
    diffs = sum(1 for ca, cb in zip(a, b, strict=True) if ca != cb)
    return diffs == 1
