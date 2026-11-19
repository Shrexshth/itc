"""
Pydantic Schemas for Uploads and Ingestion.
"""

import uuid
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class MappingPresetCreate(BaseModel):
    kind: str = Field(..., pattern=r"^(books|gstr2b)$")
    name: str = Field(..., min_length=1, max_length=128)
    mapping: Dict[str, Any]
    header_signature: str


class MappingPresetOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    kind: str
    name: str
    mapping: Dict[str, Any]
    header_signature: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class UploadOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    kind: str
    period: date
    source_format: str
    file_path: str
    sha256: str
    size_bytes: int
    status: str
    version: int
    supersedes_upload_id: Optional[uuid.UUID] = None
    row_count: Optional[int] = None
    error_summary: Optional[Dict[str, Any]] = None
    uploaded_by: Optional[uuid.UUID] = None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class UploadRowErrorOut(BaseModel):
    row_number: int
    column: str
    message: str
    raw_value: Optional[str] = None


class UploadPreviewOut(BaseModel):
    upload_id: uuid.UUID
    kind: str
    period: date
    detected_period: Optional[date] = None
    period_matches: bool
    period_mismatch_message: Optional[str] = None
    total_rows: int
    valid_rows_count: int
    error_rows_count: int
    missing_gstin_count: int = 0
    voucher_aggregated_count: int = 0
    available_sheets: List[str] = []
    detected_sheet: Optional[str] = None
    preview_rows: List[Dict[str, Any]]
    errors: List[UploadRowErrorOut]


class UploadParseCommitIn(BaseModel):
    sheet_name: Optional[str] = None
    custom_mapping: Optional[Dict[str, int]] = None
    aggregate_vouchers: bool = True


class UploadParseCommitOut(BaseModel):
    upload_id: uuid.UUID
    status: str
    row_count: int
    valid_count: int
    error_count: int
    message: str
