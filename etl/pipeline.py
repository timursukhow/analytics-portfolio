"""Minimal, production-style ETL: fetch -> validate (pydantic) -> load (SQLite).

The fetch step is a real HTTP client with retry/backoff; for an offline demo it
falls back to a small bundled batch. No secrets, no real endpoints.

Run:  python etl/pipeline.py            # uses bundled sample
      python etl/pipeline.py --url URL  # fetch JSON list from an API
"""
import argparse
import os
import sqlite3
import sys
import time
from typing import Any

import requests

sys.path.insert(0, os.path.dirname(__file__))
from models import RevenueEvent  # noqa: E402
from pydantic import ValidationError  # noqa: E402

DB = os.path.join(os.path.dirname(__file__), "..", "data", "game.db")

SAMPLE: list[dict[str, Any]] = [
    {"player_id": 1, "date": "2021-05-01", "ad_revenue": 0.12, "iap_revenue": 0.0},
    {"player_id": 2, "date": "2021-05-01", "ad_revenue": 0.30, "iap_revenue": 4.99},
    {"player_id": 3, "date": "2021-05-02", "ad_revenue": -1, "iap_revenue": 0.0},  # invalid
]


def fetch_json(url: str, retries: int = 3, backoff: float = 0.5) -> list[dict[str, Any]]:
    """GET a JSON list with simple exponential backoff on transient errors."""
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException:
            if attempt == retries:
                raise
            time.sleep(backoff * 2 ** (attempt - 1))
    return []


def validate(records: list[dict[str, Any]]) -> tuple[list[RevenueEvent], int]:
    """Split records into valid models and count of dropped invalid ones."""
    valid, dropped = [], 0
    for r in records:
        try:
            valid.append(RevenueEvent(**r))
        except ValidationError:
            dropped += 1
    return valid, dropped


def load(events: list[RevenueEvent], db: str = DB) -> None:
    con = sqlite3.connect(db)
    cur = con.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS revenue_validated("
        "player_id INT, date TEXT, ad_revenue REAL, iap_revenue REAL)")
    cur.executemany(
        "INSERT INTO revenue_validated VALUES (?,?,?,?)",
        [(e.player_id, e.date.isoformat(), e.ad_revenue, e.iap_revenue) for e in events])
    con.commit()
    con.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", help="JSON API endpoint; omit to use the bundled sample")
    args = ap.parse_args()

    raw = fetch_json(args.url) if args.url else SAMPLE
    events, dropped = validate(raw)
    load(events)
    print(f"fetched={len(raw)} valid={len(events)} dropped={dropped}")


if __name__ == "__main__":
    main()
