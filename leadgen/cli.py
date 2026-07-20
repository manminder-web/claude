from __future__ import annotations

import argparse
import sys

from leadgen import enrich, storage
from leadgen.sources import google_places, overpass

SOURCES = {
    "osm": overpass.search,
    "google": google_places.search,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="leadgen", description="Find and enrich business leads.")
    sub = parser.add_subparsers(dest="command", required=True)

    search = sub.add_parser("search", help="Search for business leads near a location.")
    search.add_argument("--category", required=True, help="Business type, e.g. 'bakery', 'lawyer', 'restaurant'")
    search.add_argument("--location", required=True, help="Free-text location, e.g. 'Austin, TX'")
    search.add_argument("--radius-km", type=float, default=10, help="Search radius in km (osm source only)")
    search.add_argument("--limit", type=int, default=50, help="Max number of leads to return")
    search.add_argument("--source", choices=SOURCES.keys(), default="osm", help="Lead data source")
    search.add_argument("--enrich", action="store_true", help="Scrape each lead's website for a contact email")
    search.add_argument("--output", default="leads.csv", help="Output file path (.csv or .json)")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "search":
        search_fn = SOURCES[args.source]
        print(f"Searching {args.source} for '{args.category}' near '{args.location}'...", file=sys.stderr)
        leads = search_fn(category=args.category, location=args.location, radius_km=args.radius_km, limit=args.limit)
        leads = storage.dedupe(leads)
        print(f"Found {len(leads)} leads.", file=sys.stderr)

        if args.enrich:
            print("Enriching leads with contact emails (this may take a while)...", file=sys.stderr)
            leads = enrich.enrich_leads(leads)

        if args.output.endswith(".json"):
            storage.write_json(leads, args.output)
        else:
            storage.write_csv(leads, args.output)
        print(f"Wrote {len(leads)} leads to {args.output}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
