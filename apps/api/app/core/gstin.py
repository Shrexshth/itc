"""
GSTIN and PAN validation utilities per Section 2 of MASTER.md.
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
    if not gstin or len(gstin) != 15:
        return False
    gstin = gstin.upper().strip()
    if not GSTIN_REGEX.match(gstin):
        return False
    if gstin[13] != "Z":
        return False
    expected_check = compute_gstin_checksum(gstin[:14])
    return gstin[14] == expected_check


def extract_pan(gstin: str) -> str:
    """Extracts the 10-character PAN from characters 3 to 12 of a GSTIN."""
    if len(gstin) < 12:
        raise ValueError("Invalid GSTIN length for PAN extraction")
    return gstin[2:12].upper()


def make_valid_gstin(state_code: str, pan: str, entity_digit: str = "1") -> str:
    """Generates a valid 15-character GSTIN with valid checksum for seeds and tests."""
    first_14 = f"{state_code:0>2}{pan.upper()}{entity_digit}Z"
    checksum = compute_gstin_checksum(first_14)
    return f"{first_14}{checksum}"
