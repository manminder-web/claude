# media_tracker

Automates the manual step in the monthly media-invoice workflow: instead of
hand-typing every campaign title, media partner, and publish date into the
Invoice Tracker spreadsheet as press releases go out, this pulls that data
from Supernewsroom (the platform the campaigns are actually submitted and
published through) and appends it to the right partner tab automatically.

## What it does and doesn't do

**Automated:** campaign title, publisher match, publish date, month
section placement, duplicate detection.

**Still manual, on purpose:** invoice number, payment status, payment date.
These only exist once the media partner sends their bill at month end —
there's nothing to pull from Supernewsroom for them. The win is that by the
time the bill arrives, the row for each campaign is already there waiting;
you're filling in three cells instead of re-creating the whole tracker from
memory or email threads.

**Out of scope, by design:**
- `Writers` and `Translators` tabs -- internal freelancer cost logs, not
  media placements, never touched.
- `ANC`, `Infomed`, `SelanagorkiniSelangorJ` tabs -- their own header rows
  say the real tracking lives in an external Google Drive folder. The sync
  engine detects this and skips them rather than writing into a sheet that
  isn't the source of truth.
- Anything Supernewsroom reports as not yet published (Submitted / Under
  Review) -- only published (and therefore billable) placements should be
  synced in.

## How it works

1. **Fetch** -- Claude calls the Supernewsroom MCP connector (`list_campaign_reports`,
   `get_campaign_detail`) to get newly published campaigns since the last
   sync. This step has to be done by Claude, in a session where your
   Supernewsroom account is connected -- there's no standalone API key this
   script can call on its own.
2. **Match** -- each campaign's publisher is matched against `partners.py`,
   a registry built from the tracker's own 53 partner tabs (tab name,
   publication, PIC, price, plus a short list of aliases/domains).
3. **Apply** -- `sync.py` inserts a new row into the matched tab, in the
   right month section, unless a title that normalizes to the same text is
   already there (skip as duplicate).
4. **Report** -- every campaign ends up in exactly one bucket: inserted,
   already present, tab tracked externally, or unmatched (needs a human to
   add a partner alias). Nothing is ever guessed into the wrong tab -- an
   unmatched publisher is reported, not silently filed under the closest
   name.

## One-time setup: confirm the partner mapping

`partners.py` only has aliases for the handful of publisher domains we've
actually seen in Supernewsroom data so far (e.g. `marketingmagazine.com.my`
→ `Marketing`, `bernama.com` → `Tier1_Bernama`). For the rest, matching
falls back to the tab's transcribed publication name, which won't always
equal Supernewsroom's publisher name.

Before relying on this for real: run a sync, look at the "Unmatched" list,
and add an alias in `partners.py` for each publisher Supernewsroom reports
that should have matched a tab. This is a one-time, ~15 minute pass; every
alias you add is permanent.

## Running a sync manually

```bash
pip install -r requirements.txt

# campaigns.json: produced by asking Claude to fetch published Supernewsroom
# campaigns since your last sync and write them out in this format --
# see media_tracker/cli.py's module docstring for the exact schema.
python -m media_tracker.cli \
  --tracker "2026_Invoice_Tracker.xlsx" \
  --campaigns campaigns.json \
  --output "2026_Invoice_Tracker.updated.xlsx"
```

Review the console report, then replace the live tracker file with the
`--output` file (or ask Claude to do both steps and upload the result back
to wherever the tracker lives).

## Making it actually automatic

Because the Supernewsroom and Google Drive connections belong to your
account, not to embedded credentials, the periodic "check for new
campaigns" step has to be run by Claude, not by a cron job calling this
script directly. The way to make that recurring without you asking each
time is a **Claude Code Trigger**:

1. In the Claude Code web UI, open this environment's Triggers/Sources
   settings and create a scheduled Trigger (e.g. daily, or weekly on
   Mondays) pointed at this repo.
2. Give it a prompt along these lines: *"Fetch newly published Supernewsroom
   campaigns since the last sync, match them against media_tracker's
   partner registry, run media_tracker.cli against the current tracker in
   Drive, and update the file in place. Report anything unmatched."*
3. Keep the tracker itself in Google Drive (rather than only as an email
   attachment) so the Trigger has a stable file to read and write back to
   each time.

This keeps the deterministic spreadsheet logic in tested code
(`media_tracker/`), while the actual data-fetching step -- which needs a
live, authenticated connection -- is driven by Claude on your schedule.

## Known quirks preserved from the original file

- Header wording, column order, and even header row (row 1 vs row 3) differ
  tab to tab; `layout.py` detects each tab's own layout rather than assuming
  one fixed schema.
- The `TIER1_NanyangCP` tab repeats a sub-media label (e.g. "Nanyang") on
  every data row instead of just the first row of a month block, unlike
  every other tab. New rows the sync engine inserts there leave that column
  blank rather than guessing the label -- cosmetically inconsistent with
  the tab's existing rows, but harmless (the row still lands in the right
  month section and the title/date are correct).
