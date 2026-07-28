"""Detect a tracker worksheet's own header row and column layout.

The 2026 Invoice Tracker has three header shapes across its 53 partner tabs
(confirmed by inspecting every sheet): header on row 3 with a "Media &
Month" grouping column, header on row 3 flat (no month grouping), and one
tab (Nanyang) with the header on row 1. Column order and exact header
wording ("Payment Status", "Payment Status  ", "Date", "Date Of
Publication", ...) also vary tab to tab. Rather than hardcode a layout per
tab, we detect it: find the row containing a "Title" header, then match
each header cell's normalized text against known field names.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from openpyxl.worksheet.worksheet import Worksheet

# Order matters: more specific patterns are tried before their broader
# substrings would also match (e.g. "date" is a substring of "payment date").
FIELD_PATTERNS: list[tuple[str, str]] = [
    ("payment_date", "payment date"),
    ("payment_status", "payment status"),
    ("invoice_no", "invoice"),
    ("media_month", "media & month"),
    ("media_month", "media&month"),
    ("media_month", "media"),
    ("title", "title"),
    ("date", "date"),
    ("amount", "amount"),
    ("details", "details"),
    ("comments", "comment"),
    ("no", "no."),
    ("no", "no"),
]

MONTH_NAMES = {
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
}


def _normalize(text: object) -> str:
    if text is None:
        return ""
    return re.sub(r"\s+", " ", str(text)).strip().lower()


@dataclass
class HeaderInfo:
    row: int
    columns: dict[str, int]  # canonical field name -> 1-indexed column


def detect_header(ws: Worksheet, max_scan_rows: int = 6) -> HeaderInfo | None:
    """Find the header row (the row containing a "Title" cell) and map
    each canonical field to the column that holds it. Returns None if no
    header row is found in the first `max_scan_rows` rows (e.g. a tab that
    only holds a "tracked externally" note)."""
    for row in ws.iter_rows(min_row=1, max_row=max_scan_rows):
        row_texts = {cell.column: _normalize(cell.value) for cell in row if cell.value is not None}
        if not any(t == "title" or t.startswith("title") for t in row_texts.values()):
            continue
        columns: dict[str, int] = {}
        for col, text in row_texts.items():
            if not text:
                continue
            for field, pattern in FIELD_PATTERNS:
                if field in columns:
                    continue
                if pattern in text:
                    columns[field] = col
                    break
        if "title" in columns:
            return HeaderInfo(row=row[0].row, columns=columns)
    return None


@dataclass
class RowInfo:
    row: int
    is_month_marker: bool
    month: str | None  # normalized (upper-cased) month label, if this or a prior row set it
    title: str | None


def parse_rows(ws: Worksheet, header: HeaderInfo) -> list[RowInfo]:
    """Walk every row below the header, tracking the current month section
    for month-grouped sheets. A row is a month marker when its
    media_month cell holds a recognized month name (or, failing that, any
    value) while its title cell is empty."""
    title_col = header.columns.get("title")
    month_col = header.columns.get("media_month")

    rows: list[RowInfo] = []
    current_month: str | None = None
    for row in ws.iter_rows(min_row=header.row + 1, max_row=ws.max_row):
        title_val = row[title_col - 1].value if title_col else None
        month_val = row[month_col - 1].value if month_col else None
        title_text = str(title_val).strip() if title_val not in (None, "") else None
        month_text = str(month_val).strip() if month_val not in (None, "") else None

        if title_text is None and month_text is not None:
            # Marker row: only treat as a new month if it actually looks
            # like one, so a sheet like Nanyang's repeated sub-media label
            # (which has no title on its own marker-less rows) doesn't get
            # mistaken for a month change.
            if month_text.lower() in MONTH_NAMES:
                current_month = month_text.upper()
            rows.append(RowInfo(row=row[0].row, is_month_marker=True, month=current_month, title=None))
            continue

        if title_text is not None:
            if month_text is not None and month_text.lower() in MONTH_NAMES:
                current_month = month_text.upper()
            rows.append(RowInfo(row=row[0].row, is_month_marker=False, month=current_month, title=title_text))
            continue

        # Fully blank row -- not appended, but doesn't reset current_month.

    return rows


def last_used_row(ws: Worksheet, header: HeaderInfo) -> int:
    """Last row index that holds any recognizable data, or the header row
    itself if the sheet is empty below it."""
    last = header.row
    for info in parse_rows(ws, header):
        last = max(last, info.row)
    return last
