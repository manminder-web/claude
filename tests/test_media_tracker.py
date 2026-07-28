from datetime import date

import openpyxl
import pytest

from media_tracker import partners
from media_tracker.models import CampaignEntry
from media_tracker.sync import apply_campaigns


@pytest.fixture
def tracker_wb():
    """A minimal workbook replicating the three real layout shapes."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # Shape 1: month-grouped, header row 3 (most partner tabs), Marketing tab.
    ws = wb.create_sheet("Marketing")
    ws["A1"] = "Account No: 514486112071 Publication: SLEDGEHAMMER COMMUNICATIONS PIC: Vishnu Price: Rm200"
    ws["A3"], ws["B3"], ws["C3"], ws["D3"], ws["E3"], ws["F3"] = (
        "No.", "Media & Month", "Title", "Date", "Invoice No.", "Payment Status",
    )
    ws["B4"] = "JANUARY"
    ws["C5"] = "From Side Hustles to RM1M Powerhouse"
    ws["D5"] = date(2026, 1, 5)

    # Shape 2: flat, no month grouping (Tier1_Bernama style).
    ws = wb.create_sheet("Tier1_Bernama")
    ws["A1"] = "Account No: 104115135197 Publication: PIC: JSAI Price: Rm 1K"
    ws["A3"], ws["B3"], ws["C3"], ws["D3"], ws["E3"] = (
        "No.", "Title", "Invoice No.", "Payment Status", "Payment Date",
    )
    ws["A4"] = 1
    ws["B4"] = "Existing Bernama story"

    # External tab -- should never be written to.
    ws = wb.create_sheet("ANC")
    ws["A1"] = "Account No: 21407100138892 Publication: METTREL MARKETING PIC: Carolynn Price: Rm200"
    ws["A4"] = "Kindly refer to this Google Folder link for all details - https://drive.google.com/..."

    return wb


def test_new_campaign_appends_to_existing_month_block(tracker_wb):
    entries = [CampaignEntry(
        title="AEON Mall KL Midtown unveils key tenants",
        publisher_name="marketingmagazine.com.my",
        publish_date=date(2026, 1, 20),
    )]
    result = apply_campaigns(tracker_wb, entries)

    assert len(result.inserted) == 1
    ws = tracker_wb["Marketing"]
    assert ws["C6"].value == "AEON Mall KL Midtown unveils key tenants"
    assert ws["D6"].value == date(2026, 1, 20)
    # invoice/payment columns must stay untouched
    assert ws["E6"].value is None
    assert ws["F6"].value is None


def test_new_campaign_creates_new_month_block(tracker_wb):
    entries = [CampaignEntry(
        title="A brand new March story",
        publisher_name="Marketing Magazine",
        publish_date=date(2026, 3, 3),
    )]
    result = apply_campaigns(tracker_wb, entries)

    assert len(result.inserted) == 1
    ws = tracker_wb["Marketing"]
    # month marker appended after existing January block, then the data row
    assert ws["B6"].value == "MARCH"
    assert ws["C7"].value == "A brand new March story"


def test_duplicate_title_is_skipped(tracker_wb):
    entries = [CampaignEntry(
        title="From Side Hustles to RM1M Powerhouse",
        publisher_name="marketingmagazine.com.my",
        publish_date=date(2026, 1, 5),
    )]
    result = apply_campaigns(tracker_wb, entries)

    assert len(result.inserted) == 0
    assert len(result.skipped_duplicate) == 1


def test_flat_sheet_appends_without_month_grouping(tracker_wb):
    entries = [CampaignEntry(
        title="A brand new Bernama story",
        publisher_name="bernama.com",
        publish_date=date(2026, 5, 1),
    )]
    result = apply_campaigns(tracker_wb, entries)

    assert len(result.inserted) == 1
    ws = tracker_wb["Tier1_Bernama"]
    assert ws["B5"].value == "A brand new Bernama story"
    assert ws["A5"].value == 2  # next sequential number


def test_external_tab_is_never_written(tracker_wb):
    entries = [CampaignEntry(
        title="Some ANC campaign",
        publisher_name="METTREL MARKETING",
        publish_date=date(2026, 2, 1),
    )]
    result = apply_campaigns(tracker_wb, entries)

    assert len(result.inserted) == 0
    assert len(result.skipped_external) == 1
    ws = tracker_wb["ANC"]
    # nothing beyond the original note was written
    assert ws["B5"].value is None


def test_unmatched_publisher_is_reported_not_guessed(tracker_wb):
    entries = [CampaignEntry(
        title="Some story on a totally unknown outlet",
        publisher_name="totallyunknownoutlet.com",
        publish_date=date(2026, 2, 1),
    )]
    result = apply_campaigns(tracker_wb, entries)

    assert len(result.inserted) == 0
    assert len(result.unmatched) == 1


def test_partner_registry_has_no_duplicate_tabs():
    tabs = [p.tab for p in partners.PARTNERS]
    assert len(tabs) == len(set(tabs))


def test_find_match_returns_none_for_empty_input():
    assert partners.find_match("", "") is None
