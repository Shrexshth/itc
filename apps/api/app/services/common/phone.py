"""
E.164 phone normalisation and validation utility for India (+91).
Handles variations: 10 digits, +91 with spaces/dashes, leading 0, etc.
"""

import re
from typing import Optional, Tuple

# Indian mobile numbers start with 6, 7, 8, or 9
INDIAN_MOBILE_REGEX = re.compile(r"^[6-9]\d{9}$")


def normalise_phone_in(raw: Optional[str]) -> Tuple[Optional[str], bool, Optional[str]]:
    """
    Normalise an Indian phone number to E.164 format (+91XXXXXXXXXX).

    Returns:
        (normalised_e164, is_valid, invalid_reason)
    """
    if not raw or not raw.strip():
        return None, False, "phone_empty"

    # Strip whitespace, dashes, parentheses, dots
    cleaned = re.sub(r"[\s\-\(\)\.]+", "", raw.strip())

    # Handle leading +91
    if cleaned.startswith("+91"):
        cleaned = cleaned[3:]
    elif cleaned.startswith("91") and len(cleaned) == 12:
        cleaned = cleaned[2:]
    elif cleaned.startswith("0") and len(cleaned) == 11:
        cleaned = cleaned[1:]

    # Check for valid 10-digit Indian mobile number
    if len(cleaned) != 10:
        return None, False, f"invalid_length_{len(cleaned)}"

    if not cleaned.isdigit():
        return None, False, "contains_non_digits"

    if not INDIAN_MOBILE_REGEX.match(cleaned):
        return None, False, f"invalid_starting_digit_{cleaned[0]}"

    return f"+91{cleaned}", True, None


def mask_phone(phone: Optional[str]) -> Optional[str]:
    """
    Mask phone number for viewer role.
    Example: +919820011111 -> +91 98*** **111
    """
    if not phone:
        return None
    # Strip spaces
    digits = phone.replace(" ", "")
    if digits.startswith("+91") and len(digits) == 13:
        return f"+91 {digits[3:5]}*** **{digits[10:13]}"
    elif len(digits) >= 10:
        return f"{digits[:2]}***{digits[-2:]}"
    return "***"
