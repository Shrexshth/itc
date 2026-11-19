"""
Streaming File Processing for Large Datasets (U13, U14).
Provides memory-bounded streaming ingestion and transactional failure isolation.
"""

from typing import Generator, List, Optional

import openpyxl

BATCH_SIZE = 1000


def stream_csv_chunks(
    file_path: str,
    delimiter: str = ",",
    encoding: str = "utf-8",
    chunk_size: int = BATCH_SIZE,
) -> Generator[List[List[str]], None, None]:
    """
    Stream a large CSV file in fixed chunks to guarantee bounded memory (U13).
    """
    import csv

    with open(file_path, "r", encoding=encoding, errors="replace") as f:
        reader = csv.reader(f, delimiter=delimiter)
        chunk: List[List[str]] = []
        for row in reader:
            if any(cell.strip() for cell in row):
                chunk.append(row)
                if len(chunk) >= chunk_size:
                    yield chunk
                    chunk = []
        if chunk:
            yield chunk


def stream_excel_chunks(
    file_path: str,
    sheet_name: Optional[str] = None,
    chunk_size: int = BATCH_SIZE,
) -> Generator[List[List[str]], None, None]:
    """
    Stream a large Excel file using openpyxl in read_only=True mode for bounded memory (U13).
    """
    wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
    target_sheet = sheet_name if sheet_name and sheet_name in wb.sheetnames else wb.sheetnames[0]
    ws = wb[target_sheet]

    chunk: List[List[str]] = []
    for row in ws.iter_rows(values_only=True):
        str_row = [str(cell).strip() if cell is not None else "" for cell in row]
        if any(str_row):
            chunk.append(str_row)
            if len(chunk) >= chunk_size:
                yield chunk
                chunk = []
    if chunk:
        yield chunk
    wb.close()
