"""
Pure monetary parsing and tolerance calculations per Section 8.0 and 8.1.
Money is always Decimal, never float for stored/compared values.
Zero I/O imports. Strictly typed.
"""

import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Union

MONEY_CLEAN_REGEX = re.compile(r"[₹\s,]+")
TWO_PLACES = Decimal("0.01")
ZERO_MONEY = Decimal("0.00")


def quantize_money(val: Decimal) -> Decimal:
    """Quantizes a Decimal to 2 decimal places using ROUND_HALF_UP."""
    return val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def parse_money(raw: Union[str, int, float, Decimal, None]) -> Decimal:
    """
    Parse monetary amounts to Decimal(14, 2) per U06:
    Handles ₹ symbol, commas, spaces, negatives in brackets (1,000.00) -> -1000.00,
    Cr / Dr suffixes: "1,000.00 Dr" -> 1000.00, "1,000.00 Cr" -> -1000.00.
    """
    if raw is None:
        raise ValueError("Amount is None")

    if isinstance(raw, Decimal):
        return quantize_money(raw)

    if isinstance(raw, (int, float)):
        return quantize_money(Decimal(str(raw)))

    text = str(raw).strip()
    if not text:
        raise ValueError("Amount is empty")

    is_negative = False

    if text.startswith("(") and text.endswith(")"):
        is_negative = True
        text = text[1:-1].strip()

    text_upper = text.upper()
    if text_upper.endswith("CR"):
        is_negative = True
        text = text[:-2].strip()
    elif text_upper.endswith("DR"):
        text = text[:-2].strip()

    cleaned = MONEY_CLEAN_REGEX.sub("", text)

    if cleaned.startswith("-"):
        is_negative = not is_negative
        cleaned = cleaned[1:].strip()

    try:
        val = Decimal(cleaned)
        if is_negative:
            val = -val
        return quantize_money(val)
    except (InvalidOperation, ValueError) as e:
        raise ValueError(f"Invalid monetary format: {raw}") from e


def within_tolerance(a: Decimal, b: Decimal, tolerance: Decimal) -> bool:
    """Checks if abs(a - b) <= tolerance using exact Decimal arithmetic."""
    return abs(a - b) <= tolerance


def amount_closeness(a: Decimal, b: Decimal, tolerance: Decimal) -> float:
    """
    Computes amount closeness in [0.0, 1.0] for match scoring (Section 8.0).
    When diff == 0 -> 1.0.
    When diff <= tolerance -> smoothly scales between 0.90 and 1.0 (or proportional to value).
    """
    diff = abs(a - b)
    if diff == ZERO_MONEY:
        return 1.0
    if diff <= tolerance:
        denom = max(abs(a), abs(b), Decimal("1.00"))
        ratio_penalty = float(diff / denom)
        # Keep small rounding differences very close to 1.0, bounded at >= 0.90 within tolerance
        return max(0.90, 1.0 - min(0.10, ratio_penalty))
    denom = max(abs(a), abs(b), Decimal("1.00"))
    return max(0.0, 1.0 - float(diff / denom))
