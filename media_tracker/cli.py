"""CLI entrypoint: apply a JSON batch of campaigns to the tracker workbook.

Usage:
    python -m media_tracker.cli \\
        --tracker "2026_Invoice_Tracker.xlsx" \\
        --campaigns campaigns.json \\
        --output "2026_Invoice_Tracker.updated.xlsx"

campaigns.json is a list of objects:
    {
        "title": "...",
        "publisher_name": "...",       # Supernewsroom publisher name
        "publisher_url": "...",        # published URL (domain used for matching), optional
        "publish_date": "2026-04-28",  # ISO date, optional
        "source_id": "...",            # Supernewsroom campaign/content id, optional
        "month": "APRIL"               # overrides the month derived from publish_date, optional
    }

This script only performs the deterministic spreadsheet edit. Fetching the
campaign list from Supernewsroom is a separate step (done by Claude via the
Supernewsroom MCP connector, since that connector is tied to your logged-in
session, not a standalone API key this script could call).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import openpyxl

from .models import CampaignEntry
from .sync import apply_campaigns


def _parse_entry(raw: dict) -> CampaignEntry:
    publish_date = None
    if raw.get("publish_date"):
        publish_date = date.fromisoformat(raw["publish_date"])
    return CampaignEntry(
        title=raw["title"],
        publisher_name=raw.get("publisher_name", ""),
        publisher_url=raw.get("publisher_url", ""),
        publish_date=publish_date,
        source_id=raw.get("source_id", ""),
        month=raw.get("month"),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tracker", required=True, type=Path, help="Path to the existing tracker .xlsx")
    parser.add_argument("--campaigns", required=True, type=Path, help="Path to campaigns.json")
    parser.add_argument("--output", required=True, type=Path, help="Path to write the updated .xlsx")
    args = parser.parse_args(argv)

    raw_entries = json.loads(args.campaigns.read_text(encoding="utf-8"))
    entries = [_parse_entry(r) for r in raw_entries]

    wb = openpyxl.load_workbook(args.tracker)
    result = apply_campaigns(wb, entries)
    wb.save(args.output)

    print(f"Inserted: {len(result.inserted)}")
    for o in result.inserted:
        print(f"  + [{o.tab}] {o.month or ''} row {o.row}: {o.title}")

    print(f"Already present (skipped): {len(result.skipped_duplicate)}")
    for o in result.skipped_duplicate:
        print(f"  = [{o.tab}] {o.title}")

    print(f"Skipped (externally tracked tab): {len(result.skipped_external)}")
    for o in result.skipped_external:
        print(f"  ~ [{o.tab}] {o.title} -- {o.reason}")

    print(f"Unmatched (need manual review): {len(result.unmatched)}")
    for o in result.unmatched:
        print(f"  ? {o.title} -- {o.reason}")

    print(f"\nSaved: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
