"""Scrape today's listings, store them and report what changed since the previous run.

python run.py [--pages N] [--date YYYY-MM-DD]
"""
import argparse
from datetime import date
from pathlib import Path

import pandas as pd

from tracker import changes, scraper, store

DB, OUT = Path("prices.db"), Path("outputs")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=5)
    ap.add_argument("--date", default=str(date.today()))
    a = ap.parse_args()
    items = scraper.scrape(max_pages=a.pages)
    con = store.connect(DB)
    print(f"saved {store.save(con, items, a.date)} observations for {a.date}")
    ch, sm = changes.changes(con), changes.summary(con)
    OUT.mkdir(exist_ok=True)
    with pd.ExcelWriter(OUT / "price_tracker.xlsx", engine="openpyxl") as xl:
        sm.to_excel(xl, sheet_name="Daily summary", index=False)
        ch.to_excel(xl, sheet_name="Changes", index=False)
    print(sm.tail(5).to_string(index=False))
    print(f"\n{len(ch)} changes vs previous scrape" if len(sm) > 1 else "\nfirst run: nothing to compare yet")
