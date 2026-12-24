# Product Price & Availability Tracker

A web scraper that records product prices and stock status on every run, stores the history in SQLite and reports what changed since the previous run: price moves, items going in or out of stock, new listings and listings that disappeared. Scheduled daily it builds a price and availability time series for a market.

It targets [books.toscrape.com](https://books.toscrape.com), a sandbox site made for scraping practice. Parsing is isolated in `parse_listing()`, so tracking another retailer means writing one new parser.

## How it works

1. `tracker/scraper.py`: follows catalogue pagination with a polite delay, extracts name, price, currency, availability and rating.
2. `tracker/store.py`: `products` and `observations` tables (one row per product per day, primary key on both).
3. `tracker/changes.py`: SQL with window functions compares the two latest scrape dates and classifies each change. A daily summary gives product counts, average price and in-stock share.
4. `run.py`: writes `outputs/price_tracker.xlsx` (daily summary + changes).

## Run it

```bash
pip install -r requirements.txt
python run.py --pages 5                  # today
python run.py --pages 5 --date 2025-01-02   # e.g. from a scheduler
pytest -q                                # parser and change detection tests (offline)
```

## Stack

Python, requests, BeautifulSoup, SQLite, SQL (CTEs, window functions), pandas, Excel, pytest
