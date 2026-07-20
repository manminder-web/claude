"""Dedupe and export leads."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from leadgen.models import Lead


def dedupe(leads: list[Lead]) -> list[Lead]:
    seen: set[str] = set()
    result: list[Lead] = []
    for lead in leads:
        key = lead.dedupe_key()
        if key in seen:
            continue
        seen.add(key)
        result.append(lead)
    return result


def write_csv(leads: list[Lead], path: str | Path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=Lead.fieldnames())
        writer.writeheader()
        for lead in leads:
            writer.writerow(lead.as_row())


def write_json(leads: list[Lead], path: str | Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump([lead.as_row() for lead in leads], f, indent=2)
