"""Scrape product listings (name, price, availability) from a paginated catalogue.

Targets books.toscrape.com, a sandbox site built for scraping practice. The parsing is
isolated in parse_listing() so a new retailer only needs a new parser.
"""
import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://books.toscrape.com/"
HEADERS = {"User-Agent": "price-tracker/1.0 (portfolio project)"}
RATING = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_listing(html: str, page_url: str) -> tuple[list[dict], str | None]:
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for art in soup.select("article.product_pod"):
        a = art.select_one("h3 a")
        price = art.select_one(".price_color").get_text(strip=True)
        stock = art.select_one(".availability").get_text(" ", strip=True)
        rating = next((RATING[c] for c in art.select_one("p.star-rating")["class"] if c in RATING), None)
        items.append({
            "product_url": urljoin(page_url, a["href"]),
            "name": a["title"],
            "price": float(re.sub(r"[^\d.]", "", price)),
            "currency": "GBP" if "£" in price else None,
            "in_stock": "in stock" in stock.lower(),
            "rating": rating,
        })
    nxt = soup.select_one("li.next a")
    return items, urljoin(page_url, nxt["href"]) if nxt else None


def scrape(start: str = BASE + "catalogue/category/books_1/index.html", max_pages: int = 5,
           delay: float = 1.0, session: requests.Session | None = None) -> list[dict]:
    s = session or requests.Session()
    url, out, pages = start, [], 0
    while url and pages < max_pages:
        r = s.get(url, headers=HEADERS, timeout=20)
        r.raise_for_status()
        r.encoding = "utf-8"
        items, url = parse_listing(r.text, r.url)
        out.extend(items)
        pages += 1
        time.sleep(delay)
    return out
