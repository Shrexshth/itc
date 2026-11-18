"""
Company Settings schema per Section 8.0 of MASTER.md.
Validates all per-company reconciliation, follow-up, quiet hours, and escalation parameters.
"""

from decimal import Decimal
from typing import List, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

ChannelStep = Literal["whatsapp", "email", "call", "owner_task", "sms"]


DEFAULT_ESCALATION_LADDER: List[ChannelStep] = [
    "whatsapp",
    "email",
    "call",
    "whatsapp",
    "call",
    "owner_task",
]


class CompanySettings(BaseModel):
    # Reconciliation Engine Parameters
    amount_tolerance_total: Decimal = Field(
        default=Decimal("1.00"),
        ge=Decimal("0.00"),
        le=Decimal("10.00"),
        description="Amount tolerance per invoice (total) in rupees (Range: ₹0 to ₹10)",
    )
    taxable_value_tolerance: Decimal = Field(
        default=Decimal("1.00"),
        ge=Decimal("0.00"),
        le=Decimal("10.00"),
        description="Taxable-value tolerance in rupees (Range: ₹0 to ₹10)",
    )
    inv_no_fuzzy_threshold: float = Field(
        default=0.90,
        ge=0.80,
        le=1.00,
        description="Invoice-number fuzzy threshold ratio (Range: 0.80 to 1.00)",
    )
    probable_match_date_window_days: int = Field(
        default=5,
        ge=0,
        le=30,
        description="Probable-match date window in days (Range: 0 to 30)",
    )
    look_back_window_months: int = Field(
        default=6,
        ge=1,
        le=12,
        description="Look-back window for late-filed invoices (Range: 1 to 12 monthly 2B files)",
    )

    # Follow-up & Timing Parameters
    default_reminder_gap_hours: int = Field(
        default=48,
        ge=1,
        le=720,  # 30 days
        description="Default reminder gap in hours when no promised date (Range: 1h to 30d)",
    )
    send_window_start: str = Field(
        default="09:30",
        description="Follow-up send window start time in IST (HH:MM)",
    )
    send_window_end: str = Field(
        default="18:30",
        description="Follow-up send window end time in IST (HH:MM)",
    )
    quiet_hours_include_sundays: bool = Field(
        default=True,
        description="Quiet hours include Sundays",
    )
    call_window_start: str = Field(
        default="10:00",
        description="Voice call window start time in IST (HH:MM)",
    )
    call_window_end: str = Field(
        default="18:00",
        description="Voice call window end time in IST (HH:MM)",
    )

    # Escalation & Limits
    max_attempts: int = Field(
        default=6,
        ge=2,
        le=20,
        description="Max attempts per case before escalation (Range: 2 to 20)",
    )
    max_broken_promises: int = Field(
        default=2,
        ge=1,
        le=5,
        description="Max broken promises before escalation (Range: 1 to 5)",
    )
    grace_days: int = Field(
        default=2,
        ge=0,
        le=15,
        description="Grace days after vendor GSTR-1 due date before first chase (Range: 0 to 15)",
    )
    max_wa_per_contact_24h: int = Field(
        default=1,
        ge=1,
        le=3,
        description="Max WhatsApp messages per contact per 24h without reply (Range: 1 to 3)",
    )
    max_emails_per_contact_24h: int = Field(
        default=1,
        ge=1,
        le=3,
        description="Max emails per contact per 24h (Range: 1 to 3)",
    )
    max_calls_per_vendor_day: int = Field(
        default=2,
        ge=1,
        le=4,
        description="Max call attempts per vendor per day (Range: 1 to 4)",
    )
    escalation_ladder: List[ChannelStep] = Field(
        default_factory=lambda: list(DEFAULT_ESCALATION_LADDER),
        description="Escalation sequence of outreach channels",
    )

    # Vendor & Operational Settings
    promise_check_time: str = Field(
        default="10:00",
        description="Promise check time next working day in IST (HH:MM)",
    )
    itc_deadline_alert_lead_days: List[int] = Field(
        default_factory=lambda: [30, 7],
        description="Lead days before Section 16(4) ITC deadline to trigger alerts",
    )
    vendor_token_validity_days: int = Field(
        default=14,
        ge=1,
        le=60,
        description="Vendor public link token validity in days (Range: 1 to 60)",
    )
    llm_confidence_threshold: float = Field(
        default=0.80,
        ge=0.60,
        le=0.95,
        description="LLM confidence threshold for auto-apply of promise date (Range: 0.60 to 0.95)",
    )
    proof_retention_years: int = Field(
        default=8,
        ge=1,
        le=15,
        description="Proof records retention period in years (Range: 1 to 15)",
    )
    max_invoices_per_message: int = Field(
        default=10,
        ge=3,
        le=25,
        description="Max invoices listed in one message before link (Range: 3 to 25)",
    )

    # Security & Sessions
    session_timeout_hours: int = Field(
        default=12,
        ge=1,
        le=72,
        description="Session timeout in hours (Default: 12)",
    )
    login_lockout_attempts: int = Field(
        default=5,
        ge=3,
        le=10,
        description="Login attempts before lockout (Default: 5)",
    )
    login_lockout_minutes: int = Field(
        default=15,
        ge=5,
        le=60,
        description="Lockout duration in minutes (Default: 15)",
    )

    @field_validator("escalation_ladder")
    @classmethod
    def validate_ladder_non_empty(cls, v: List[ChannelStep]) -> List[ChannelStep]:
        if not v:
            raise ValueError("Escalation ladder must contain at least one step")
        return v

    @model_validator(mode="after")
    def validate_ladder_matches_attempts(self) -> "CompanySettings":
        if len(self.escalation_ladder) != self.max_attempts:
            raise ValueError(
                f"escalation_ladder length ({len(self.escalation_ladder)}) "
                f"must match max_attempts ({self.max_attempts})"
            )
        return self
