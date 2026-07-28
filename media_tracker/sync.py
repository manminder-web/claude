"""Core sync engine: apply a batch of CampaignEntry records to the tracker workbook."""

from __future__ import annotations

import re

from openpyxl.workbook import Workbook

from . import layout, partners
from .models import CampaignEntry, SyncOutcome, SyncResult

_PUNCT_RE = re.compile(r"[^\w\s]", re.UNICODE)
_SPACE_RE = re.compile(r"\s+")


def _normalize_title(title: str) -> str:
    text = _PUNCT_RE.sub("", title or "").lower()
    return _SPACE_RE.sub(" ", text).strip()


def _next_no(ws, header) -> int | None:
    no_col = header.columns.get("no")
    if not no_col:
        return None
    best = 0
    for row in ws.iter_rows(min_row=header.row + 1, max_row=ws.max_row):
        val = row[no_col - 1].value
        if isinstance(val, (int, float)):
            best = max(best, int(val))
    return best + 1


def _write_row(ws, header, row: int, entry: CampaignEntry) -> None:
    if "no" in header.columns:
        n = _next_no(ws, header)
        if n is not None:
            ws.cell(row=row, column=header.columns["no"], value=n)
    ws.cell(row=row, column=header.columns["title"], value=entry.title)
    if "date" in header.columns and entry.publish_date is not None:
        ws.cell(row=row, column=header.columns["date"], value=entry.publish_date)
    # invoice_no / payment_status / payment_date are left blank on purpose --
    # they only exist once the partner's bill arrives.


def apply_campaigns(wb: Workbook, entries: list[CampaignEntry]) -> SyncResult:
    result = SyncResult.empty()

    for entry in entries:
        partner = partners.find_match(entry.publisher_name, entry.publisher_url)
        if partner is None:
            result.unmatched.append(SyncOutcome(
                tab="", title=entry.title,
                reason=f"no tracker tab matched publisher {entry.publisher_name!r}",
            ))
            continue

        if partner.external:
            result.skipped_external.append(SyncOutcome(
                tab=partner.tab, title=entry.title,
                reason="tab is tracked in an external Google Drive folder, not this sheet",
            ))
            continue

        if partner.tab not in wb.sheetnames:
            result.unmatched.append(SyncOutcome(
                tab=partner.tab, title=entry.title,
                reason="matched tab name not found in this workbook",
            ))
            continue

        ws = wb[partner.tab]
        header = layout.detect_header(ws)
        if header is None:
            result.unmatched.append(SyncOutcome(
                tab=partner.tab, title=entry.title,
                reason="could not find a header row with a Title column",
            ))
            continue

        rows = layout.parse_rows(ws, header)
        norm_new = _normalize_title(entry.title)
        if any(r.title and _normalize_title(r.title) == norm_new for r in rows):
            result.skipped_duplicate.append(SyncOutcome(
                tab=partner.tab, title=entry.title, reason="already present in this tab",
            ))
            continue

        month = entry.month or (entry.publish_date.strftime("%B").upper() if entry.publish_date else None)

        if "media_month" in header.columns and month:
            month_rows = [r for r in rows if not r.is_month_marker and r.month == month]
            if month_rows:
                insert_at = max(r.row for r in month_rows) + 1
                ws.insert_rows(insert_at)
                _write_row(ws, header, insert_at, entry)
                data_row = insert_at
            else:
                last = layout.last_used_row(ws, header)
                marker_row = last + 1
                data_row = last + 2
                ws.cell(row=marker_row, column=header.columns["media_month"], value=month)
                _write_row(ws, header, data_row, entry)
        else:
            last = layout.last_used_row(ws, header)
            data_row = last + 1
            _write_row(ws, header, data_row, entry)

        result.inserted.append(SyncOutcome(tab=partner.tab, title=entry.title, month=month, row=data_row))

    return result
