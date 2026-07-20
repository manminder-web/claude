"""Enrich leads with a contact email scraped from their own public website.

Respects robots.txt and rate-limits requests. Only looks at the homepage and
a small set of conventional contact-page paths -- no site-wide crawling.
"""

from __future__ import annotations

import re
import time
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests

from leadgen.models import Lead

USER_AGENT = "leadgen/0.1 (business lead prospecting tool)"
CONTACT_PATHS = ("", "/contact", "/contact-us", "/about", "/about-us")
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
# Common placeholder/asset extensions that show up in obfuscated "emails" on pages.
EXCLUDED_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")


def _robots_allows(base_url: str, path: str) -> bool:
    parsed = urlparse(base_url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = RobotFileParser()
    try:
        rp.set_url(robots_url)
        rp.read()
    except Exception:
        return True  # no robots.txt or unreadable -> assume allowed
    return rp.can_fetch(USER_AGENT, urljoin(base_url, path))


def _extract_email(html: str) -> str:
    for match in EMAIL_RE.findall(html):
        if not match.lower().endswith(EXCLUDED_SUFFIXES):
            return match
    return ""


def find_email(website: str, delay_s: float = 1.0, timeout_s: float = 10.0) -> str:
    """Best-effort: fetch a website's homepage/contact pages and pull the first email found."""
    if not website:
        return ""

    base_url = website if website.startswith("http") else f"https://{website}"

    for path in CONTACT_PATHS:
        if not _robots_allows(base_url, path):
            continue
        try:
            resp = requests.get(
                urljoin(base_url, path),
                headers={"User-Agent": USER_AGENT},
                timeout=timeout_s,
            )
        except requests.RequestException:
            time.sleep(delay_s)
            continue

        time.sleep(delay_s)

        if resp.status_code != 200:
            continue

        email = _extract_email(resp.text)
        if email:
            return email

    return ""


def enrich_leads(leads: list[Lead], delay_s: float = 1.0) -> list[Lead]:
    for lead in leads:
        if lead.website and not lead.email:
            lead.email = find_email(lead.website, delay_s=delay_s)
    return leads
