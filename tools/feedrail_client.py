"""Minimal REST client for the public FeedRail B2B Data Feeds API (stdlib only)."""

from __future__ import annotations

import csv
import io
import json
import os
from typing import Any
from urllib import error, parse, request

BASE_URL = "https://getfeedrail.com"
REQUEST_TIMEOUT_SECONDS = 30
PLUGIN_VERSION = "0.1.0"
ALLOWED_VERTICALS = ("proptech", "freight", "dach")

US_STATE_CODES = {
    "alabama": "AL",
    "alaska": "AK",
    "arizona": "AZ",
    "arkansas": "AR",
    "california": "CA",
    "colorado": "CO",
    "connecticut": "CT",
    "delaware": "DE",
    "district of columbia": "DC",
    "florida": "FL",
    "georgia": "GA",
    "hawaii": "HI",
    "idaho": "ID",
    "illinois": "IL",
    "indiana": "IN",
    "iowa": "IA",
    "kansas": "KS",
    "kentucky": "KY",
    "louisiana": "LA",
    "maine": "ME",
    "maryland": "MD",
    "massachusetts": "MA",
    "michigan": "MI",
    "minnesota": "MN",
    "mississippi": "MS",
    "missouri": "MO",
    "montana": "MT",
    "nebraska": "NE",
    "nevada": "NV",
    "new hampshire": "NH",
    "new jersey": "NJ",
    "new mexico": "NM",
    "new york": "NY",
    "north carolina": "NC",
    "north dakota": "ND",
    "ohio": "OH",
    "oklahoma": "OK",
    "oregon": "OR",
    "pennsylvania": "PA",
    "rhode island": "RI",
    "south carolina": "SC",
    "south dakota": "SD",
    "tennessee": "TN",
    "texas": "TX",
    "utah": "UT",
    "vermont": "VT",
    "virginia": "VA",
    "washington": "WA",
    "west virginia": "WV",
    "wisconsin": "WI",
    "wyoming": "WY",
}


class FeedRailApiError(RuntimeError):
    """Raised when FeedRail returns an error or an unusable response."""


def clean_text(value: Any) -> str:
    return str(value or "").strip()


def clean_int(value: Any, default: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        parsed = default
    return max(minimum, min(maximum, parsed))


def normalize_vertical(value: Any) -> str:
    vertical = clean_text(value).lower()
    if vertical not in ALLOWED_VERTICALS:
        raise FeedRailApiError("vertical must be one of proptech, freight or dach.")
    return vertical


def normalize_state(value: Any) -> str:
    raw = clean_text(value)
    if not raw:
        return ""
    code_upper = raw.upper()
    if len(code_upper) == 2 and code_upper.isalpha():
        return code_upper
    key = " ".join(raw.lower().replace(".", "").split())
    code = US_STATE_CODES.get(key)
    if not code:
        raise FeedRailApiError(
            "state must be a two-letter US state code such as TX or a state name such as Texas."
        )
    return code


def build_url(path: str, params: dict[str, Any] | None = None) -> str:
    query = {key: value for key, value in (params or {}).items() if value not in (None, "")}
    url = f"{BASE_URL}{path}"
    if query:
        url = f"{url}?{parse.urlencode(query)}"
    return url


def _request(path: str, params: dict[str, Any] | None = None, *, raw: bool = False) -> Any:
    url = build_url(path, params)
    headers = {
        "Accept": "text/csv" if raw else "application/json",
        "User-Agent": f"feedrail-dify-plugin/{PLUGIN_VERSION}",
    }
    if os.environ.get("FEEDRAIL_QA_PROBE") == "1":
        headers["X-IE-Probe"] = "1"
    req = request.Request(url, headers=headers, method="GET")
    try:
        with request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            body = response.read()
    except error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", errors="replace")[:200]
        except Exception:
            detail = ""
        raise FeedRailApiError(f"FeedRail HTTP {exc.code}: {detail or exc.reason}") from exc
    except error.URLError as exc:
        raise FeedRailApiError(
            f"Could not reach FeedRail: {getattr(exc, 'reason', 'network error')}"
        ) from exc
    except TimeoutError as exc:
        raise FeedRailApiError(
            f"FeedRail timed out after {REQUEST_TIMEOUT_SECONDS} seconds."
        ) from exc
    if raw:
        return body.decode("utf-8", errors="replace")
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FeedRailApiError("FeedRail returned a non-JSON response.") from exc
    if not isinstance(payload, dict):
        raise FeedRailApiError("FeedRail returned an unexpected response shape.")
    return payload


def get_metrics() -> dict[str, Any]:
    return _request("/api/metrics")


def get_plans(vertical: str = "") -> dict[str, Any]:
    selected = clean_text(vertical).lower()
    if selected and selected not in ALLOWED_VERTICALS:
        raise FeedRailApiError("vertical must be one of proptech, freight or dach.")
    return _request("/api/plans", {"vertical": selected})


def _sample_params(vertical: str, filter_value: str, limit: int) -> dict[str, Any]:
    params: dict[str, Any] = {"limit": clean_int(limit, 10, 1, 50)}
    if vertical == "freight":
        params["filter"] = normalize_state(filter_value)
    else:
        params["filter"] = clean_text(filter_value)
    return params


def get_sample(vertical: str, filter_value: str = "", limit: int = 10) -> dict[str, Any]:
    normalized = normalize_vertical(vertical)
    return _request(f"/api/samples/{normalized}", _sample_params(normalized, filter_value, limit))


def get_sample_csv(vertical: str, filter_value: str = "", limit: int = 10) -> str:
    normalized = normalize_vertical(vertical)
    params = _sample_params(normalized, filter_value, limit)
    params["format"] = "csv"
    return _request(f"/api/samples/{normalized}", params, raw=True)


def _matches_any(row: dict[str, Any], needle: str, keys: tuple[str, ...]) -> bool:
    lowered = needle.lower()
    return any(lowered in str(row.get(key) or "").lower() for key in keys)


def filter_proptech_rows(
    rows: list[dict[str, Any]], filter_value: str = ""
) -> tuple[list[dict[str, Any]], bool]:
    needle = clean_text(filter_value)
    if not needle:
        return list(rows), False
    matched = [row for row in rows if _matches_any(row, needle, ("source", "country", "city"))]
    return matched, len(matched) != len(rows)


def filter_freight_rows(
    rows: list[dict[str, Any]], state: str = ""
) -> tuple[list[dict[str, Any]], bool]:
    code = normalize_state(state)
    if not code:
        return list(rows), False
    matched = [row for row in rows if str(row.get("phy_state") or "").upper() == code]
    return matched, len(matched) != len(rows)


def filter_dach_rows(
    rows: list[dict[str, Any]], filter_value: str = ""
) -> tuple[list[dict[str, Any]], bool]:
    needle = clean_text(filter_value)
    if not needle:
        return list(rows), False
    matched = [row for row in rows if _matches_any(row, needle, ("feed_type", "portal"))]
    return matched, len(matched) != len(rows)


def filter_csv_text(
    vertical: str, csv_text: str, filter_value: str = ""
) -> tuple[str, list[dict[str, Any]], bool]:
    normalized = normalize_vertical(vertical)
    reader = csv.DictReader(io.StringIO(csv_text))
    fieldnames = list(reader.fieldnames or [])
    rows = [dict(row) for row in reader]
    if normalized == "proptech":
        rows, fallback = filter_proptech_rows(rows, filter_value)
    elif normalized == "freight":
        rows, fallback = filter_freight_rows(rows, filter_value)
    else:
        rows, fallback = filter_dach_rows(rows, filter_value)
    if not fieldnames:
        return "", rows, fallback
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue(), rows, fallback


def display_error(exc: Exception) -> str:
    return str(exc) or exc.__class__.__name__
