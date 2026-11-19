"""
Pure business logic for Vendors, Contacts, and Consents.
"""

import uuid
from typing import Any, Dict, List, Optional

from app.services.common.email import mask_email, validate_email_format
from app.services.common.gstin import extract_pan, validate_gstin
from app.services.common.phone import mask_phone, normalise_phone_in

SUPPORTED_LANGUAGES = {"en", "hi", "mr"}
SUPPORTED_FILING_FREQUENCIES = {"monthly", "qrmp"}
SUPPORTED_VENDOR_STATUSES = {"active", "composition", "unregistered", "gstin_inactive", "blocked"}
SUPPORTED_CHANNELS = {"whatsapp", "email", "voice", "sms"}
SUPPORTED_CONSENT_SOURCES = {"import", "vendor_reply", "staff_entry", "link_page"}
SUPPORTED_CONSENT_STATUSES = {"granted", "revoked", "unknown"}


def normalise_vendor_data(
    name: str,
    gstin: str,
    filing_frequency: Optional[str] = None,
    preferred_language: Optional[str] = None,
    is_sensitive: bool = False,
    owner_user_id: Optional[uuid.UUID] = None,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Normalise and validate vendor input data.
    Enforces F44 (default language 'en') and default filing frequency 'monthly'.
    """
    clean_gstin = gstin.strip().upper()
    if not validate_gstin(clean_gstin):
        raise ValueError(f"Invalid GSTIN format or checksum: {clean_gstin}")

    pan = extract_pan(clean_gstin)
    state_code = clean_gstin[:2]

    lang = (preferred_language or "en").lower().strip()
    if lang not in SUPPORTED_LANGUAGES:
        # F44: Language preference missing or invalid defaults to English
        lang = "en"

    freq = (filing_frequency or "monthly").lower().strip()
    if freq not in SUPPORTED_FILING_FREQUENCIES:
        freq = "monthly"

    return {
        "name": name.strip(),
        "gstin": clean_gstin,
        "pan": pan,
        "state_code": state_code,
        "filing_frequency": freq,
        "preferred_language": lang,
        "is_sensitive": bool(is_sensitive),
        "owner_user_id": owner_user_id,
        "notes": notes.strip() if notes else None,
    }


def validate_contact_value(
    kind: str,
    value: str,
) -> tuple[str, bool, Optional[str]]:
    """
    Validate contact value based on kind (whatsapp, phone, email).
    Returns (normalised_value, is_valid, invalid_reason).
    """
    kind = kind.lower().strip()
    if kind in ("whatsapp", "phone"):
        norm_phone, is_valid, reason = normalise_phone_in(value)
        return norm_phone or value.strip(), is_valid, reason
    elif kind == "email":
        norm_email, is_valid, reason = validate_email_format(value)
        return norm_email or value.strip().lower(), is_valid, reason
    else:
        return value.strip(), False, f"unsupported_contact_kind_{kind}"


def compute_vendor_contact_status(contacts: List[Dict[str, Any]]) -> str:
    """
    Compute contact status for vendor (F01).
    Returns 'has_valid_contact' or 'no_valid_contact'.
    """
    has_valid = any(c.get("is_valid", False) for c in contacts)
    return "has_valid_contact" if has_valid else "no_valid_contact"


def mask_contact_for_viewer(contact: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mask contact value for viewer role per Section 7.3.
    """
    masked = dict(contact)
    val = contact.get("value")
    kind = contact.get("kind", "")
    if kind in ("whatsapp", "phone"):
        masked["value"] = mask_phone(val)
    elif kind == "email":
        masked["value"] = mask_email(val)
    return masked
