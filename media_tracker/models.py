"""Data model for a single campaign-publisher placement to sync into the tracker."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class CampaignEntry:
    title: str
    publisher_name: str
    publish_date: date | None = None
    publisher_url: str = ""
    source_id: str = ""  # Supernewsroom campaign/content id, for traceability only
    month: str | None = None  # overrides the month derived from publish_date, if set


@dataclass
class SyncOutcome:
    tab: str
    title: str
    month: str | None = None
    row: int | None = None
    reason: str = ""


@dataclass
class SyncResult:
    inserted: list[SyncOutcome]
    skipped_duplicate: list[SyncOutcome]
    skipped_external: list[SyncOutcome]
    unmatched: list[SyncOutcome]

    @classmethod
    def empty(cls) -> "SyncResult":
        return cls(inserted=[], skipped_duplicate=[], skipped_external=[], unmatched=[])
