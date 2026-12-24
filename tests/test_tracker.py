import sqlite3

from tracker import changes, scraper, store

HTML = """
<ol>
<li><article class="product_pod"><p class="star-rating Three"></p>
<h3><a href="a-book_1/index.html" title="A Book">A Book</a></h3>
<div class="product_price"><p class="price_color">£51.77</p>
<p class="instock availability"><i></i> In stock</p></div></article></li>
<li><article class="product_pod"><p class="star-rating One"></p>
<h3><a href="b-book_2/index.html" title="B Book">B Book</a></h3>
<div class="product_price"><p class="price_color">£10.00</p>
<p class="availability"> Out of stock</p></div></article></li>
</ol>
<ul class="pager"><li class="next"><a href="page-2.html">next</a></li></ul>
"""


def test_parse_listing():
    items, nxt = scraper.parse_listing(HTML, "https://example.test/catalogue/page-1.html")
    assert [i["name"] for i in items] == ["A Book", "B Book"]
    assert items[0]["price"] == 51.77 and items[0]["currency"] == "GBP"
    assert items[0]["in_stock"] and not items[1]["in_stock"]
    assert items[0]["rating"] == 3
    assert nxt == "https://example.test/catalogue/page-2.html"


def test_change_detection():
    con = store.connect(":memory:")
    day1 = [{"product_url": "u1", "name": "A", "price": 10.0, "currency": "GBP", "in_stock": True, "rating": 3},
            {"product_url": "u2", "name": "B", "price": 5.0, "currency": "GBP", "in_stock": True, "rating": 2},
            {"product_url": "u3", "name": "C", "price": 7.0, "currency": "GBP", "in_stock": True, "rating": 2}]
    store.save(con, day1, "2025-01-01")
    day2 = [dict(day1[0], price=12.0), dict(day1[1], in_stock=False),
            {"product_url": "u4", "name": "D", "price": 3.0, "currency": "GBP", "in_stock": True, "rating": 5}]
    store.save(con, day2, "2025-01-02")
    ch = changes.changes(con).set_index("name")["change_type"].to_dict()
    assert ch == {"A": "price change", "B": "availability change", "C": "missing from latest scrape", "D": "new listing"}
    assert changes.summary(con)["products"].tolist() == [3, 3]
