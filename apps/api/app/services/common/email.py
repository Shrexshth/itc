"""
Email validation and masking utilities.
"""

import re
from typing import Optional, Tuple

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


def validate_email_format(raw: Optional[str]) -> Tuple[Optional[str], bool, Optional[str]]:
    """
    Validate and normalise email address to lowercase.

    Returns:
        (normalised_email, is_valid, invalid_reason)
    """
    if not raw or not raw.strip():
        return None, False, "email_empty"

    email = raw.strip().lower()

    if len(email) > 254:
        return None, False, "email_too_long"

    if not EMAIL_REGEX.match(email):
        return None, False, "invalid_email_format"

    return email, True, None


def mask_email(email: Optional[str]) -> Optional[str]:
    """
    Mask email address for viewer role.
    Example: priya@acme.com -> p***@acme.com
    """
    if not email:
        return None
    if "@" not in email:
        return "***"
    local_part, domain = email.split("@", 1)
    masked_local = f"{local_part}***" if len(local_part) <= 1 else f"{local_part[0]}***"
    return f"{masked_local}@{domain}"
