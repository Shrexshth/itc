"""
Period Detection and Mismatch Blocking (U03).
"""

from collections import Counter
from datetime import date
from typing import List, Optional


class PeriodMismatchError(Exception):
    def __init__(self, selected_period: date, detected_period: date, message: str):
        super().__init__(message)
        self.selected_period = selected_period
        self.detected_period = detected_period
        self.message = message


def detect_file_period(dates: List[date]) -> Optional[date]:
    """
    Detect dominant month (first day of month) from a list of invoice dates.
    Returns date(year, month, 1) or None if no valid dates.
    """
    if not dates:
        return None

    periods = [date(d.year, d.month, 1) for d in dates]
    counter = Counter(periods)
    most_common, count = counter.most_common(1)[0]
    return most_common


def verify_period_match(selected_period: date, detected_period: Optional[date]) -> None:
    """
    Verify that the selected period matches the detected period (U03).
    Raises PeriodMismatchError if there is a mismatch.
    """
    if detected_period is None:
        return

    # Normalise selected period to first of month
    norm_selected = date(selected_period.year, selected_period.month, 1)

    if norm_selected != detected_period:
        sel_str = norm_selected.strftime("%B %Y")
        det_str = detected_period.strftime("%B %Y")
        raise PeriodMismatchError(
            selected_period=norm_selected,
            detected_period=detected_period,
            message=(
                f"Selected period ({sel_str}) does not match the invoices detected in this file ({det_str}). "
                f"Please select {det_str} or click 'Use detected period'."
            ),
        )
