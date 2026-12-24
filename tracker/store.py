"""SQLite storage: products, and one observation per product per scrape date."""
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    product_id  INTEGER PRIMARY KEY,
    product_url TEXT UNIQUE NOT NULL,
    name        TEXT NOT NULL,
    first_seen  DATE NOT NULL
);
CREATE TABLE IF NOT EXISTS observations (
    product_id  INTEGER NOT NULL REFERENCES products(product_id),
    observed_on DATE NOT NULL,
    price       REAL NOT NULL,
    currency    TEXT,
    in_stock    INTEGER NOT NULL,
    rating      INTEGER,
    PRIMARY KEY (product_id, observed_on)
);
"""


def connect(path: Path | str) -> sqlite3.Connection:
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    return con


def save(con: sqlite3.Connection, items: list[dict], observed_on: str) -> int:
    for it in items:
        con.execute("INSERT OR IGNORE INTO products (product_url, name, first_seen) VALUES (?, ?, ?)",
                    (it["product_url"], it["name"], observed_on))
        pid = con.execute("SELECT product_id FROM products WHERE product_url = ?", (it["product_url"],)).fetchone()[0]
        con.execute("INSERT OR REPLACE INTO observations VALUES (?, ?, ?, ?, ?, ?)",
                    (pid, observed_on, it["price"], it["currency"], int(it["in_stock"]), it["rating"]))
    con.commit()
    return len(items)
