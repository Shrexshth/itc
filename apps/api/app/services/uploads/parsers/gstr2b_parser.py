"""
GSTR-2B Ingestion Parser (U12).
Parses official GSTN portal JSON and Excel formats into identical normalised rows.
"""

import io
import json
import re
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional

import openpyxl
from pydantic import BaseModel

from app.core.gstin import extract_pan
from app.services.recon.normalise import (
    financial_year,
    normalise_invoice_no,
    parse_date,
    parse_money,
)


class Gstr2bRowError(BaseModel):
    row_number: int
    column: str
    message: str
    raw_value: Optional[str] = None


class NormalisedGstr2bRow(BaseModel):
    row_number: int
    gstin: str
    pan: str
    inv_no_raw: str
    inv_no_norm: str
    inv_no_core: str
    inv_date: date
    posting_date: Optional[date] = None
    fy: str
    taxable: Decimal
    igst: Decimal
    cgst: Decimal
    sgst: Decimal
    cess: Decimal
    total: Decimal
    doc_type: str = "invoice"
    flags: List[str] = []
    source_section: str = "b2b"
    supplier_filing_period: Optional[str] = None
    supplier_filing_date: Optional[date] = None
    itc_available: bool = True
    itc_reason: Optional[str] = None
    pos: Optional[str] = None
    reverse_charge: bool = False
    original_ref: Optional[str] = None
    raw: Dict[str, Any] = {}


class Gstr2bParseResult(BaseModel):
    total_invoices: int
    valid_rows_count: int
    error_rows_count: int
    detected_period: Optional[date] = None
    rows: List[NormalisedGstr2bRow]
    errors: List[Gstr2bRowError]
    preview_rows: List[Dict[str, Any]]
    source_format: str  # 'json' or 'excel'


def parse_gstr2b_json(content_bytes: bytes) -> Gstr2bParseResult:
    """
    Parse official GSTN portal GSTR-2B JSON file per U12.
    """
    text = content_bytes.decode("utf-8-sig", errors="replace")
    data = json.loads(text)

    # Some portal downloads have top-level wrapper or direct data
    docdata = data.get("data", {}).get("docdata", {})
    if not docdata and "docdata" in data:
        docdata = data["docdata"]
    elif not docdata and any(k in data for k in ("b2b", "cdnr", "b2ba", "isd")):
        docdata = data

    rows: List[NormalisedGstr2bRow] = []
    errors: List[Gstr2bRowError] = []
    dates: List[date] = []
    row_num = 1

    # 1. B2B & B2BA
    for section_name in ("b2b", "b2ba"):
        for supplier in docdata.get(section_name, []):
            ctin = supplier.get("ctin", "").strip().upper()
            pan = extract_pan(ctin) if len(ctin) >= 12 else ""

            for inv in supplier.get("inv", []):
                inum = str(inv.get("inum", "")).strip()
                norm_inv, core_inv = normalise_invoice_no(inum)

                try:
                    inv_date = parse_date(inv.get("idt"))
                    dates.append(inv_date)
                    fy = financial_year(inv_date)
                except Exception as e:
                    errors.append(
                        Gstr2bRowError(
                            row_number=row_num,
                            column="idt",
                            message=str(e),
                            raw_value=str(inv.get("idt")),
                        )
                    )
                    inv_date = date.today()
                    fy = financial_year(inv_date)

                # Items aggregation
                items = inv.get("items", [])
                taxable = sum(
                    (Decimal(str(it.get("txval", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))
                igst = sum(
                    (Decimal(str(it.get("iamt", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))
                cgst = sum(
                    (Decimal(str(it.get("camt", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))
                sgst = sum(
                    (Decimal(str(it.get("samt", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))
                cess = sum(
                    (Decimal(str(it.get("csamt", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))

                total = Decimal(str(inv.get("val", taxable + igst + cgst + sgst + cess))).quantize(
                    Decimal("0.01")
                )

                itc_avl = inv.get("itcavl", "Y").upper() == "Y"
                rchrg = inv.get("rchrg", "N").upper() == "Y"

                rows.append(
                    NormalisedGstr2bRow(
                        row_number=row_num,
                        gstin=ctin,
                        pan=pan,
                        inv_no_raw=inum,
                        inv_no_norm=norm_inv,
                        inv_no_core=core_inv,
                        inv_date=inv_date,
                        fy=fy,
                        taxable=taxable,
                        igst=igst,
                        cgst=cgst,
                        sgst=sgst,
                        cess=cess,
                        total=total,
                        doc_type="invoice",
                        source_section=section_name,
                        itc_available=itc_avl,
                        itc_reason=inv.get("rsn"),
                        pos=inv.get("pos"),
                        reverse_charge=rchrg,
                        raw=inv,
                    )
                )
                row_num += 1

    # 2. CDNR & CDNRA (Credit/Debit Notes)
    for section_name in ("cdnr", "cdnra"):
        for supplier in docdata.get(section_name, []):
            ctin = supplier.get("ctin", "").strip().upper()
            pan = extract_pan(ctin) if len(ctin) >= 12 else ""

            for nt in supplier.get("nt", []):
                ntnum = str(nt.get("ntnum", "")).strip()
                norm_inv, core_inv = normalise_invoice_no(ntnum)

                try:
                    nt_date = parse_date(nt.get("ntdt"))
                    dates.append(nt_date)
                    fy = financial_year(nt_date)
                except Exception as e:
                    errors.append(
                        Gstr2bRowError(
                            row_number=row_num,
                            column="ntdt",
                            message=str(e),
                            raw_value=str(nt.get("ntdt")),
                        )
                    )
                    nt_date = date.today()
                    fy = financial_year(nt_date)

                items = nt.get("items", [])
                taxable = sum(
                    (Decimal(str(it.get("txval", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))
                igst = sum(
                    (Decimal(str(it.get("iamt", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))
                cgst = sum(
                    (Decimal(str(it.get("camt", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))
                sgst = sum(
                    (Decimal(str(it.get("samt", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))
                cess = sum(
                    (Decimal(str(it.get("csamt", 0))) for it in items), Decimal("0.00")
                ).quantize(Decimal("0.01"))

                total = Decimal(str(nt.get("val", taxable + igst + cgst + sgst + cess))).quantize(
                    Decimal("0.01")
                )

                nttyp = nt.get("nttyp", "C").upper()
                doc_type = "credit_note" if nttyp == "C" else "debit_note"

                itc_avl = nt.get("itcavl", "Y").upper() == "Y"
                rchrg = nt.get("rchrg", "N").upper() == "Y"

                rows.append(
                    NormalisedGstr2bRow(
                        row_number=row_num,
                        gstin=ctin,
                        pan=pan,
                        inv_no_raw=ntnum,
                        inv_no_norm=norm_inv,
                        inv_no_core=core_inv,
                        inv_date=nt_date,
                        fy=fy,
                        taxable=taxable,
                        igst=igst,
                        cgst=cgst,
                        sgst=sgst,
                        cess=cess,
                        total=total,
                        doc_type=doc_type,
                        source_section=section_name,
                        itc_available=itc_avl,
                        itc_reason=nt.get("rsn"),
                        pos=nt.get("pos"),
                        reverse_charge=rchrg,
                        raw=nt,
                    )
                )
                row_num += 1

    from app.services.uploads.period_detector import detect_file_period

    detected_period = detect_file_period(dates)

    preview = [r.model_dump() for r in rows[:20]]

    return Gstr2bParseResult(
        total_invoices=len(rows),
        valid_rows_count=len(rows),
        error_rows_count=len(errors),
        detected_period=detected_period,
        rows=rows,
        errors=errors,
        preview_rows=preview,
        source_format="json",
    )


def parse_gstr2b_excel(content_bytes: bytes) -> Gstr2bParseResult:
    """
    Parse official GSTN GSTR-2B Excel file per U12 producing rows identical to JSON.
    """
    wb = openpyxl.load_workbook(io.BytesIO(content_bytes), data_only=True)
    rows: List[NormalisedGstr2bRow] = []
    errors: List[Gstr2bRowError] = []
    dates: List[date] = []
    row_num = 1

    # Map sheets to section names
    sheet_section_map = {
        "B2B": "b2b",
        "B2BA": "b2ba",
        "CDNR": "cdnr",
        "CDNRA": "cdnra",
        "ISD": "isd",
        "IMPG": "impg",
    }

    for sheet_name, section in sheet_section_map.items():
        if sheet_name not in wb.sheetnames:
            continue
        ws = wb[sheet_name]

        # Scan for header row (contains 'GSTIN of Supplier' or 'Invoice number' or 'Note number')
        sheet_rows = list(ws.iter_rows(values_only=True))
        if not sheet_rows:
            continue

        header_idx = 0
        header_map: Dict[str, int] = {}
        for idx, r in enumerate(sheet_rows[:15]):
            cells = [re.sub(r"[^a-zA-Z0-9]+", "", str(c).strip().lower()) for c in r if c]
            if any("gstin" in c for c in cells) and any(
                "invoice" in c or "note" in c for c in cells
            ):
                header_idx = idx
                for col_idx, c in enumerate(r):
                    if not c:
                        continue
                    clean = re.sub(r"[^a-zA-Z0-9]+", "", str(c).strip().lower())
                    if "gstin" in clean:
                        header_map["gstin"] = col_idx
                    elif "invoicenumber" in clean or "notenumber" in clean:
                        header_map["inv_no"] = col_idx
                    elif "invoicedate" in clean or "notedate" in clean:
                        header_map["inv_date"] = col_idx
                    elif "invoicetype" in clean or "notetype" in clean:
                        header_map["doc_type"] = col_idx
                    elif "invoicevalue" in clean or "notevalue" in clean:
                        header_map["total"] = col_idx
                    elif "taxable" in clean:
                        header_map["taxable"] = col_idx
                    elif "integratedtax" in clean or "igst" in clean:
                        header_map["igst"] = col_idx
                    elif "centraltax" in clean or "cgst" in clean:
                        header_map["cgst"] = col_idx
                    elif "statetax" in clean or "sgst" in clean:
                        header_map["sgst"] = col_idx
                    elif "cess" in clean:
                        header_map["cess"] = col_idx
                    elif "itcavailability" in clean or "itc" in clean:
                        header_map["itcavl"] = col_idx
                    elif "reason" in clean:
                        header_map["rsn"] = col_idx
                    elif "reversecharge" in clean:
                        header_map["rchrg"] = col_idx
                    elif "placeofsupply" in clean or "pos" in clean:
                        header_map["pos"] = col_idx
                break

        if "gstin" not in header_map or "inv_no" not in header_map:
            continue

        def get_c(field: str, row_cells: Any, h_map: Dict[str, int]) -> str:
            ci = h_map.get(field)
            if ci is not None and ci < len(row_cells) and row_cells[ci] is not None:
                return str(row_cells[ci]).strip()
            return ""

        for r in sheet_rows[header_idx + 1 :]:
            ctin = get_c("gstin", r, header_map).upper()
            if not ctin or ctin.lower() == "none":
                continue

            pan = extract_pan(ctin) if len(ctin) >= 12 else ""
            inum = get_c("inv_no", r, header_map)
            norm_inv, core_inv = normalise_invoice_no(inum)

            raw_d = get_c("inv_date", r, header_map)
            try:
                inv_date = parse_date(raw_d)
                dates.append(inv_date)
                fy = financial_year(inv_date)
            except Exception as e:
                errors.append(
                    Gstr2bRowError(
                        row_number=row_num, column="inv_date", message=str(e), raw_value=raw_d
                    )
                )
                inv_date = date.today()
                fy = financial_year(inv_date)

            def get_money(field: str, row_cells: Any, h_map: Dict[str, int]) -> Decimal:
                m_str = get_c(field, row_cells, h_map) or "0.00"
                try:
                    return parse_money(m_str)
                except Exception:
                    return Decimal("0.00")

            taxable = get_money("taxable", r, header_map)
            igst = get_money("igst", r, header_map)
            cgst = get_money("cgst", r, header_map)
            sgst = get_money("sgst", r, header_map)
            cess = get_money("cess", r, header_map)
            total = get_money("total", r, header_map)
            if total == Decimal("0.00"):
                total = taxable + igst + cgst + sgst + cess

            doc_type_raw = get_c("doc_type", r, header_map).lower()
            if "credit" in doc_type_raw or section in ("cdnr", "cdnra"):
                doc_type = "credit_note"
            elif "debit" in doc_type_raw:
                doc_type = "debit_note"
            else:
                doc_type = "invoice"

            itc_avl = get_c("itcavl", r, header_map).upper() in ("Y", "YES", "TRUE", "")
            rchrg = get_c("rchrg", r, header_map).upper() in ("Y", "YES", "TRUE")

            rows.append(
                NormalisedGstr2bRow(
                    row_number=row_num,
                    gstin=ctin,
                    pan=pan,
                    inv_no_raw=inum,
                    inv_no_norm=norm_inv,
                    inv_no_core=core_inv,
                    inv_date=inv_date,
                    fy=fy,
                    taxable=taxable,
                    igst=igst,
                    cgst=cgst,
                    sgst=sgst,
                    cess=cess,
                    total=total,
                    doc_type=doc_type,
                    source_section=section,
                    itc_available=itc_avl,
                    itc_reason=get_c("rsn", r, header_map) or None,
                    pos=get_c("pos", r, header_map) or None,
                    reverse_charge=rchrg,
                    raw={"raw_row": [str(c) for c in r]},
                )
            )
            row_num += 1

    from app.services.uploads.period_detector import detect_file_period

    detected_period = detect_file_period(dates)

    preview = [r.model_dump() for r in rows[:20]]

    return Gstr2bParseResult(
        total_invoices=len(rows),
        valid_rows_count=len(rows),
        error_rows_count=len(errors),
        detected_period=detected_period,
        rows=rows,
        errors=errors,
        preview_rows=preview,
        source_format="excel",
    )
