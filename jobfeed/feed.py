"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""

from __future__ import annotations

import json
import re
from typing import Any, Optional
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

TRACKING_PARAMS = {
    "ref",
    "fbclid",
    "gclid",
    "yclid",
    "mc_cid",
    "mc_eid",
    "igshid",
    "_hsenc",
    "_hsmi",
    "source",
}


def _clean_text(value: Optional[str]) -> str:
    return " ".join((value or "").strip().split())


def _normalize_url(url: Optional[str]) -> str:
    raw = (url or "").strip()
    if not raw:
        return ""
    parts = urlsplit(raw)
    kept_params = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not (k.lower().startswith("utm_") or k.lower() in TRACKING_PARAMS)
    ]
    clean_query = urlencode(sorted(kept_params))
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, clean_query, ""))


def load(path: str = "data/jobs.json") -> list[dict[str, Any]]:
    """Load job listings from a JSON file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city: str) -> str:
    """Normalize city names case-insensitively while applying known aliases."""
    cleaned = _clean_text(city)
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned.lower(), cleaned.title())


def min_years(experience: str) -> Optional[int]:
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None


def is_fresher(job: dict[str, Any]) -> bool:
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience") or "")
    return y is not None and y <= 1


def dedupe(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove duplicate listings by normalized (company, title, city) or base URL."""
    seen_keys: set[tuple[str, str, str]] = set()
    seen_urls: set[str] = set()
    out: list[dict[str, Any]] = []
    for job in jobs:
        key = (
            _clean_text(job.get("company")).lower(),
            _clean_text(job.get("title")).lower(),
            normalize_city(job.get("city") or "").lower(),
        )
        clean_url = _normalize_url(job.get("url"))
        if key in seen_keys or (clean_url and clean_url in seen_urls):
            continue
        seen_keys.add(key)
        if clean_url:
            seen_urls.add(clean_url)
        out.append(job)
    return out


def fresher_feed(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return deduplicated fresher-eligible jobs with normalized city names."""
    return [dict(j, city=normalize_city(j.get("city") or "")) for j in dedupe(jobs) if is_fresher(j)]


def search(
    jobs: list[dict[str, Any]],
    city: Optional[str] = None,
    role_contains: Optional[str] = None,
    fresher_only: bool = True,
) -> list[dict[str, Any]]:
    """Filter, normalize, deduplicate, and sort jobs newest first."""
    target_city = normalize_city(city).lower() if _clean_text(city) else None
    role_query = _clean_text(role_contains).lower() if _clean_text(role_contains) else None

    results: list[dict[str, Any]] = []
    for job in dedupe(jobs):
        if fresher_only and not is_fresher(job):
            continue
        normalized_city = normalize_city(job.get("city") or "")
        if target_city and normalized_city.lower() != target_city:
            continue
        title = job.get("title") or ""
        if role_query and role_query not in title.lower():
            continue
        results.append(dict(job, city=normalized_city))

    results.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return results
