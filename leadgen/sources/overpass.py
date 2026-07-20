"""Find businesses via free, public OpenStreetMap data (Nominatim + Overpass)."""

from __future__ import annotations

import time
from typing import Iterable

import requests

from leadgen.models import Lead

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = "leadgen/0.1 (business lead prospecting tool)"


class OverpassError(RuntimeError):
    pass


def geocode(location: str) -> tuple[float, float]:
    """Resolve a free-text location (e.g. 'Austin, TX') to (lat, lon) via Nominatim."""
    resp = requests.get(
        NOMINATIM_URL,
        params={"q": location, "format": "json", "limit": 1},
        headers={"User-Agent": USER_AGENT},
        timeout=15,
    )
    resp.raise_for_status()
    results = resp.json()
    if not results:
        raise OverpassError(f"could not geocode location: {location!r}")
    return float(results[0]["lat"]), float(results[0]["lon"])


def _build_query(category: str, lat: float, lon: float, radius_m: int) -> str:
    # category is matched against common OSM tags for named places of business.
    return f"""
    [out:json][timeout:25];
    (
      nwr["shop"="{category}"](around:{radius_m},{lat},{lon});
      nwr["amenity"="{category}"](around:{radius_m},{lat},{lon});
      nwr["office"="{category}"](around:{radius_m},{lat},{lon});
      nwr["craft"="{category}"](around:{radius_m},{lat},{lon});
    );
    out center tags;
    """


def _element_to_lead(el: dict, category: str, city: str) -> Lead | None:
    tags = el.get("tags", {})
    name = tags.get("name")
    if not name:
        return None

    if "lat" in el and "lon" in el:
        lat, lon = el["lat"], el["lon"]
    else:
        center = el.get("center", {})
        lat, lon = center.get("lat"), center.get("lon")

    street = tags.get("addr:street", "")
    housenumber = tags.get("addr:housenumber", "")
    addr_city = tags.get("addr:city", city)
    address_parts = [p for p in (f"{housenumber} {street}".strip(), addr_city) if p]

    return Lead(
        name=name,
        category=category,
        address=", ".join(address_parts),
        city=addr_city,
        phone=tags.get("phone") or tags.get("contact:phone", ""),
        website=tags.get("website") or tags.get("contact:website", ""),
        lat=lat,
        lon=lon,
        source="openstreetmap",
    )


def search(category: str, location: str, radius_km: float = 10, limit: int = 50) -> list[Lead]:
    """Search for businesses of a given category near a location.

    category: an OSM tag value, e.g. 'bakery', 'car_repair', 'lawyer', 'restaurant'.
    location: free-text place name, e.g. 'Austin, TX'.
    """
    lat, lon = geocode(location)
    time.sleep(1)  # be polite to Nominatim before hitting Overpass

    query = _build_query(category, lat, lon, int(radius_km * 1000))
    resp = requests.post(
        OVERPASS_URL,
        data={"data": query},
        headers={"User-Agent": USER_AGENT},
        timeout=30,
    )
    resp.raise_for_status()
    elements = resp.json().get("elements", [])

    leads: list[Lead] = []
    seen: set[str] = set()
    for el in elements:
        lead = _element_to_lead(el, category, location)
        if lead is None:
            continue
        key = lead.dedupe_key()
        if key in seen:
            continue
        seen.add(key)
        leads.append(lead)
        if len(leads) >= limit:
            break

    return leads
