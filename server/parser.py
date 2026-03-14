import re
from typing import Any

COUNTRY_NAMES: dict[str, str] = {
    "IN": "India", "US": "United States", "GB": "United Kingdom", "CA": "Canada",
    "AU": "Australia", "DE": "Germany", "FR": "France", "JP": "Japan", "BR": "Brazil",
    "RU": "Russia", "CN": "China", "IT": "Italy", "ES": "Spain", "MX": "Mexico",
    "PL": "Poland", "NL": "Netherlands", "SE": "Sweden", "NO": "Norway", "FI": "Finland",
}


def _find_coords(obj: Any) -> tuple[float, float] | None:
    if isinstance(obj, list) and len(obj) >= 4:
        a, b = obj[2], obj[3]
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            if -90 <= a <= 90 and -180 <= b <= 180:
                return (float(a), float(b))
    if isinstance(obj, list):
        for item in obj:
            r = _find_coords(item)
            if r:
                return r
    elif isinstance(obj, dict):
        for v in obj.values():
            r = _find_coords(v)
            if r:
                return r
    return None


def _find_location(obj: Any) -> str | None:
    if isinstance(obj, list) and len(obj) >= 1:
        first = obj[0]
        if isinstance(first, list) and len(first) >= 1:
            s = first[0]
            if isinstance(s, str) and ", " in s:
                return s
        if isinstance(first, str) and ", " in first:
            return first
    if isinstance(obj, list):
        for item in obj:
            r = _find_location(item)
            if r:
                return r
    elif isinstance(obj, dict):
        for v in obj.values():
            r = _find_location(v)
            if r:
                return r
    return None


def _find_country_code(obj: Any) -> str | None:
    if isinstance(obj, str) and len(obj) == 2 and obj.isupper() and obj != "EN":
        return obj
    if isinstance(obj, list):
        for item in obj:
            r = _find_country_code(item)
            if r:
                return r
    elif isinstance(obj, dict):
        for v in obj.values():
            r = _find_country_code(v)
            if r:
                return r
    return None


def find_image_id(obj: Any) -> str | None:
    if isinstance(obj, list) and len(obj) >= 2 and obj[0] == 2:
        s = obj[1]
        if isinstance(s, str) and re.match(r"^[A-Za-z0-9_-]{20,}$", s):
            return s
    if isinstance(obj, str) and obj.startswith("IMAGE_ALLEYCAT|"):
        return obj.split("|", 1)[1]
    if isinstance(obj, list):
        for item in obj:
            r = find_image_id(item)
            if r:
                return r
    elif isinstance(obj, dict):
        for v in obj.values():
            r = find_image_id(v)
            if r:
                return r
    return None


def _parse_location(loc_str: str) -> tuple[str, str]:
    parts = [p.strip() for p in loc_str.split(",", 1)]
    if len(parts) >= 2:
        return parts[0], parts[1]
    return loc_str, ""


def extract_all(data: Any) -> dict[str, Any]:
    coords = _find_coords(data)
    loc_str = _find_location(data)
    country_code = _find_country_code(data)
    city, state = _parse_location(loc_str) if loc_str else ("", "")
    country = COUNTRY_NAMES.get(country_code or "", country_code or "")
    url = f"https://www.google.com/maps?q={coords[0]},{coords[1]}&z=12" if coords else None
    embed_url = f"https://www.google.com/maps?q={coords[0]},{coords[1]}&z=12&output=embed" if coords else None
    return {
        "coords": coords,
        "city": city,
        "state": state,
        "country": country,
        "country_code": country_code or "",
        "url": url,
        "embed_url": embed_url,
    }
