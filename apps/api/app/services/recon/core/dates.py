"""
Pure date parsing, financial year, IST conversion, and GST deadline utilities.
Per Section 8.0, 8.1, R26, R27, R29, R30, R37, U05.
Zero I/O imports. Strictly typed.
"""

from datetime import date, datetime, timedelta, timezone
from typing import Optional, Union

from app.services.recon.core.types import FilingFrequency, ItcDeadlineMode

IST_TZ = timezone(timedelta(hours=5, minutes=30))

DATE_FORMATS = (
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%d.%m.%Y",
    "%d/%m/%y",
    "%d-%m-%y",
    "%d.%m.%y",
    "%d-%b-%Y",
    "%d-%b-%y",
    "%d %b %Y",
    "%d %b %y",
    "%d-%B-%Y",
    "%Y-%m-%d",
    "%Y/%m/%d",
)


def to_ist_date(dt: datetime) -> date:
    """Converts a datetime (naive treated as UTC, or aware) to IST calendar date (R37)."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(IST_TZ).date()


def parse_date(raw: Union[date, datetime, int, float, str, None]) -> date:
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

    if isinstance(raw, (int, float)):
        try:
            excel_base = datetime(1899, 12, 30)
            return (excel_base + timedelta(days=float(raw))).date()
        except Exception as e:
            raise ValueError(f"Invalid Excel serial date: {raw}") from e

    text = str(raw).strip()
    if not text:
        raise ValueError("Date is empty")

    if text.isdigit() and 30000 <= int(text) <= 70000:
        excel_base = datetime(1899, 12, 30)
        return (excel_base + timedelta(days=int(text))).date()

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue

    raise ValueError(f"Unable to parse date: {raw}")


def financial_year(d: date) -> str:
    """
    Compute Indian Financial Year (April to March) from date (R37).
    Example: 2024-04-01 -> '2024-25', 2024-03-31 -> '2023-24'.
    """
    if d.month >= 4:
        start_year = d.year
        end_year = (d.year + 1) % 100
    else:
        start_year = d.year - 1
        end_year = d.year % 100
    return f"{start_year}-{end_year:02d}"


def date_closeness(d1: date, d2: date, window_days: int) -> float:
    """
    Computes date closeness in [0.0, 1.0] for match scoring (Section 8.0).
    """
    diff_days = abs((d1 - d2).days)
    if diff_days == 0:
        return 1.0
    if window_days <= 0:
        return 0.0
    if diff_days > window_days:
        return 0.0
    return max(0.0, 1.0 - (diff_days / float(window_days)))


def compute_itc_deadline(
    fy: str,
    mode: ItcDeadlineMode = "nov_30",
    annual_return_date: Optional[date] = None,
) -> date:
    """
    Computes Section 16(4) ITC claim deadline for an invoice's financial year (R29).
    For FY 'YYYY-YY' (e.g., '2024-25'), default is 30 November of YYYY+1 (2025-11-30).
    If mode == 'annual_return' and annual_return_date is provided, returns min(nov_30, annual_return_date).
    """
    start_year = int(fy.split("-")[0])
    nov_30 = date(start_year + 1, 11, 30)
    if mode == "annual_return" and annual_return_date is not None:
        return min(nov_30, annual_return_date)
    return nov_30


def gstr1_due_date_for_period(period: date, filing_frequency: FilingFrequency) -> date:
    """
    Returns the statutory GSTR-1 due date for the given return period (first of month).
    - Monthly: 11th of the following month.
    - QRMP: 13th of the month following the quarter end.
    """
    if filing_frequency == "monthly":
        if period.month == 12:
            return date(period.year + 1, 1, 11)
        return date(period.year, period.month + 1, 11)

    # QRMP quarterly due dates (13th of month after quarter)
    if period.month in (4, 5, 6):
        return date(period.year, 7, 13)
    if period.month in (7, 8, 9):
        return date(period.year, 10, 13)
    if period.month in (10, 11, 12):
        return date(period.year + 1, 1, 13)
    # Q4: Jan, Feb, Mar
    return date(period.year, 4, 13)


def compute_chase_eligible_from(
    period: date,
    filing_frequency: FilingFrequency,
    gstr2b_gen_date: Optional[date],
    grace_days: int,
) -> date:
    """
    Computes chase_eligible_from per R26, R27 and Section 8.1:
    Relevant GSTR-1 due date (and 2B generation date if provided) plus grace days.
    """
    due_dt = gstr1_due_date_for_period(period, filing_frequency)
    base_dt = max(due_dt, gstr2b_gen_date) if gstr2b_gen_date is not None else due_dt
    return base_dt + timedelta(days=grace_days)


def check_180_day_rule(
    inv_date: date,
    paid_date: Optional[date],
    as_of_date: date,
) -> Optional[str]:
    """
    Evaluates Rule 37 (180-day payment rule) per R30 & R31:
    - If paid_date is known: flag if paid > 180 days after inv_date.
    - If paid_date is None: use inv_date and label 'unpaid_status_unknown*' when approaching/over 180 days.
    """
    if paid_date is not None:
        if (paid_date - inv_date).days > 180:
            return "over_180_days_paid_late"
        return None

    days_elapsed = (as_of_date - inv_date).days
    if days_elapsed >= 180:
        return "unpaid_status_unknown_over_180_days"
    if days_elapsed >= 150:
        return "unpaid_status_unknown_approaching_180_days"
    return "unpaid_status_unknown"
