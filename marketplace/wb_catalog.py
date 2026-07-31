"""Client for the public Wildberries catalog search API.

Uses only the public search endpoint (search.wb.ru) — no auth, no tokens, no
business data. Demonstrates a typical marketplace integration: HTTP with
retry/backoff on rate limits, response parsing and pydantic validation.

Run a live demo:  python -m marketplace.fetch_brand "askona" --pages 2
"""
from __future__ import annotations

import time
import urllib.parse
from typing import Any

import requests

from .models import Product

SEARCH_URL = "https://search.wb.ru/exactmatch/ru/common/v8/search"
DEFAULT_PARAMS = {
    "appType": "1", "curr": "rub", "dest": "-1257786",
    "resultset": "catalog", "sort": "popular", "spp": "30", "lang": "ru",
}
HEADERS = {"User-Agent": "portfolio-wb-client/1.0", "Accept": "*/*"}


def fetch_page(query: str, page: int = 1, retries: int = 3, backoff: float = 0.5) -> dict[str, Any]:
    """Fetch one catalog page. Retries on 429 / transient errors with backoff."""
    params = {**DEFAULT_PARAMS, "query": query, "page": str(page)}
    url = f"{SEARCH_URL}?{urllib.parse.urlencode(params)}"
    resp = None
    for attempt in range(1, retries + 1):
        resp = requests.get(url, headers=HEADERS, timeout=20)
        if resp.status_code == 429:                      # rate limited — back off and retry
            time.sleep(backoff * 2 ** (attempt - 1))
            continue
        resp.raise_for_status()
        return resp.json()
    resp.raise_for_status()                              # retries exhausted
    return {}


def _price(product: dict[str, Any]) -> float | None:
    """WB nests the final price (in kopecks) under sizes[].price."""
    for size in product.get("sizes", []):
        price = size.get("price") or {}
        for key in ("product", "total"):
            if price.get(key):
                return price[key] / 100
    return None


def parse_products(raw: dict[str, Any]) -> list[Product]:
    """Pure parser: raw API response -> validated Product models.

    Kept separate from fetch_page so it can be unit-tested without network.
    """
    products = raw.get("products") or (raw.get("data") or {}).get("products") or []
    result = []
    for p in products:
        result.append(Product(
            id=p["id"],
            name=p.get("name", ""),
            brand=p.get("brand"),
            price=_price(p),
            rating=p.get("reviewRating") or p.get("rating"),
            feedbacks=p.get("feedbacks", 0),
            supplier=p.get("supplier"),
        ))
    return result


def search(query: str, pages: int = 1, pause: float = 0.4) -> list[Product]:
    """Fetch and parse up to `pages` catalog pages for a query."""
    items: list[Product] = []
    for page in range(1, pages + 1):
        parsed = parse_products(fetch_page(query, page))
        if not parsed:
            break
        items.extend(parsed)
        time.sleep(pause)                                # be polite to the API
    return items
