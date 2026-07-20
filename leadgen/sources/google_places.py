"""Optional lead source using the Google Places API (requires GOOGLE_PLACES_API_KEY).

Higher data quality than OpenStreetMap but requires a paid/metered API key:
https://developers.google.com/maps/documentation/places/web-service
"""

from __future__ import annotations

import os

import requests

from leadgen.models import Lead

TEXT_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


class GooglePlacesError(RuntimeError):
    pass


def _get_api_key() -> str:
    api_key = os.environ.get("GOOGLE_PLACES_API_KEY")
    if not api_key:
        raise GooglePlacesError(
            "GOOGLE_PLACES_API_KEY is not set; export it or use the 'osm' source instead"
        )
    return api_key


def _fetch_details(place_id: str, api_key: str) -> dict:
    resp = requests.get(
        DETAILS_URL,
        params={
            "place_id": place_id,
            "fields": "name,formatted_address,formatted_phone_number,website",
            "key": api_key,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json().get("result", {})


def search(category: str, location: str, radius_km: float = 10, limit: int = 50) -> list[Lead]:
    api_key = _get_api_key()

    resp = requests.get(
        TEXT_SEARCH_URL,
        params={"query": f"{category} in {location}", "key": api_key},
        timeout=15,
    )
    resp.raise_for_status()
    payload = resp.json()
    if payload.get("status") not in ("OK", "ZERO_RESULTS"):
        raise GooglePlacesError(f"Places API error: {payload.get('status')} {payload.get('error_message', '')}")

    leads: list[Lead] = []
    for place in payload.get("results", [])[:limit]:
        details = _fetch_details(place["place_id"], api_key)
        loc = place.get("geometry", {}).get("location", {})
        leads.append(
            Lead(
                name=details.get("name") or place.get("name", ""),
                category=category,
                address=details.get("formatted_address") or place.get("formatted_address", ""),
                city=location,
                phone=details.get("formatted_phone_number", ""),
                website=details.get("website", ""),
                lat=loc.get("lat"),
                lon=loc.get("lng"),
                source="google_places",
            )
        )

    return leads
