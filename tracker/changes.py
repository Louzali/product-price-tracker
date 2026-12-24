"""Compare the two latest scrape dates: price changes, stock changes, new and missing products."""
import sqlite3

import pandas as pd

CHANGES_SQL = """
WITH dates AS (
    SELECT observed_on, ROW_NUMBER() OVER (ORDER BY observed_on DESC) AS rn
    FROM (SELECT DISTINCT observed_on FROM observations)
),
cur  AS (SELECT o.* FROM observations o JOIN dates d ON d.observed_on = o.observed_on AND d.rn = 1),
prev AS (SELECT o.* FROM observations o JOIN dates d ON d.observed_on = o.observed_on AND d.rn = 2)
SELECT p.name,
       prev.price AS previous_price, cur.price AS current_price,
       ROUND(100.0 * (cur.price - prev.price) / prev.price, 1) AS price_change_pct,
       prev.in_stock AS was_in_stock, cur.in_stock AS now_in_stock,
       CASE
         WHEN prev.product_id IS NULL THEN 'new listing'
         WHEN cur.product_id IS NULL THEN 'missing from latest scrape'
         WHEN cur.price <> prev.price THEN 'price change'
         WHEN cur.in_stock <> prev.in_stock THEN 'availability change'
       END AS change_type
FROM products p
LEFT JOIN cur  ON cur.product_id = p.product_id
LEFT JOIN prev ON prev.product_id = p.product_id
WHERE (cur.product_id IS NOT NULL OR prev.product_id IS NOT NULL)
  AND (prev.product_id IS NULL OR cur.product_id IS NULL
       OR cur.price <> prev.price OR cur.in_stock <> prev.in_stock)
ORDER BY change_type, ABS(cur.price - prev.price) DESC
"""

SUMMARY_SQL = """
SELECT observed_on, COUNT(*) AS products, ROUND(AVG(price), 2) AS avg_price,
       ROUND(100.0 * AVG(in_stock), 1) AS in_stock_pct
FROM observations GROUP BY observed_on ORDER BY observed_on
"""


def changes(con: sqlite3.Connection) -> pd.DataFrame:
    return pd.read_sql(CHANGES_SQL, con)


def summary(con: sqlite3.Connection) -> pd.DataFrame:
    return pd.read_sql(SUMMARY_SQL, con)
