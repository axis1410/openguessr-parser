import hashlib
import json
import os
import sys
import time

import psycopg
from psycopg.rows import dict_row

from config import DATABASE_URL
from parser import find_image_id

RETRIES = int(os.environ.get("DB_RETRIES", "5"))
RETRY_INTERVAL = int(os.environ.get("DB_RETRY_INTERVAL", "5"))


def wait_for_db() -> None:
    for attempt in range(1, RETRIES + 1):
        try:
            with psycopg.connect(DATABASE_URL, connect_timeout=5) as conn:
                conn.execute("SELECT 1")
            return
        except Exception as e:
            if attempt == RETRIES:
                print(f"Database connection failed after {RETRIES} attempts: {e}", file=sys.stderr)
                sys.exit(1)
            print(f"Database connection failed (attempt {attempt}/{RETRIES}), retrying in {RETRY_INTERVAL}s...", file=sys.stderr)
            time.sleep(RETRY_INTERVAL)


def _get_conn() -> psycopg.Connection:
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def _init() -> None:
    with _get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS parsed (
                key TEXT PRIMARY KEY,
                coords_lat DOUBLE PRECISION,
                coords_lng DOUBLE PRECISION,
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
    img_id = find_image_id(data)
    if img_id:
        return f"img:{img_id}"
    return "hash:" + hashlib.sha256(
        json.dumps(data, sort_keys=True, default=str).encode()
    ).hexdigest()


def get(data: object) -> dict | None:
    _init()
    k = _key(data)
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT coords_lat, coords_lng, city, state, country, country_code, url, embed_url FROM parsed WHERE key = %s",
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
            INSERT INTO parsed (key, coords_lat, coords_lng, city, state, country, country_code, url, embed_url)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (key) DO UPDATE SET
                coords_lat = EXCLUDED.coords_lat,
                coords_lng = EXCLUDED.coords_lng,
                city = EXCLUDED.city,
                state = EXCLUDED.state,
                country = EXCLUDED.country,
                country_code = EXCLUDED.country_code,
                url = EXCLUDED.url,
                embed_url = EXCLUDED.embed_url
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
