"""Demo: fetch a brand's products from Wildberries and store them in SQLite.

Run: python -m marketplace.fetch_brand "askona" --pages 2
"""
import argparse
import os
import sqlite3
import statistics

from .wb_catalog import search

DB = os.path.join(os.path.dirname(__file__), "..", "data", "wb_catalog.db")


def save(products, db: str = DB) -> None:
    con = sqlite3.connect(db)
    con.execute(
        "CREATE TABLE IF NOT EXISTS wb_products("
        "id INTEGER PRIMARY KEY, name TEXT, brand TEXT, price REAL,"
        " rating REAL, feedbacks INTEGER, supplier TEXT)")
    con.executemany(
        "INSERT OR REPLACE INTO wb_products VALUES (?,?,?,?,?,?,?)",
        [(p.id, p.name, p.brand, p.price, p.rating, p.feedbacks, p.supplier)
         for p in products])
    con.commit()
    con.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("query", help="brand or search term")
    ap.add_argument("--pages", type=int, default=1)
    args = ap.parse_args()

    products = search(args.query, pages=args.pages)
    save(products)

    prices = [p.price for p in products if p.price]
    print(f"query='{args.query}': {len(products)} товаров")
    if prices:
        print(f"медиана цены: {statistics.median(prices):.0f} ₽")
    print("топ-5 по отзывам:")
    for p in sorted(products, key=lambda x: x.feedbacks, reverse=True)[:5]:
        print(f"  {p.name[:40]:40} | {p.price} ₽ | ★{p.rating} | отз:{p.feedbacks}")


if __name__ == "__main__":
    main()
