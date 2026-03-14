import hashlib
import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "cache.db"


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _init() -> None:
    with _get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS parsed (
                key TEXT PRIMARY KEY,
                coords_lat REAL,
                coords_lng REAL,
                city TEXT,
                state TEXT,
                country TEXT,
                country_code TEXT,
                url TEXT,
                embed_url TEXT
            )
        """)
        conn.commit()


def _key(data: object) -> str:
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, default=str).encode()
    ).hexdigest()


def get(data: object) -> dict | None:
    _init()
    k = _key(data)
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT coords_lat, coords_lng, city, state, country, country_code, url, embed_url FROM parsed WHERE key = ?",
            (k,),
        ).fetchone()
    if row is None:
        return None
    coords = (row["coords_lat"], row["coords_lng"]) if row["coords_lat"] is not None else None
    return {
        "coords": coords,
        "city": row["city"] or "",
        "state": row["state"] or "",
        "country": row["country"] or "",
        "country_code": row["country_code"] or "",
        "url": row["url"],
        "embed_url": row["embed_url"],
    }


def store(data: object, out: dict) -> None:
    _init()
    k = _key(data)
    coords = out.get("coords")
    lat = coords[0] if coords else None
    lng = coords[1] if coords else None
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO parsed (key, coords_lat, coords_lng, city, state, country, country_code, url, embed_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                k,
                lat,
                lng,
                out.get("city", ""),
                out.get("state", ""),
                out.get("country", ""),
                out.get("country_code", ""),
                out.get("url"),
                out.get("embed_url"),
            ),
        )
        conn.commit()
