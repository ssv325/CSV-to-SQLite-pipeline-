"""Load messy order data from CSV, clean it, and store it in a SQLite database.

Run:
    python clean_and_load.py

Reads  data/orders_raw.csv and data/products.csv
Writes warehouse.db (tables: products, orders)
"""

import argparse
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

# Date formats we accept, tried in this order.
DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%d %b %Y"]

SCHEMA = """
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    product_id   TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    unit_price   REAL NOT NULL
);

CREATE TABLE orders (
    order_id   TEXT PRIMARY KEY,
    customer   TEXT NOT NULL,
    product_id TEXT NOT NULL REFERENCES products (product_id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    order_date TEXT NOT NULL,          -- ISO format: YYYY-MM-DD
    country    TEXT NOT NULL
);
"""


def parse_date(value):
    """Try each known date format. Return an ISO date string, or None if nothing matches."""
    if pd.isna(value):
        return None
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(str(value).strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def clean_orders(orders, valid_product_ids):
    """Clean the raw orders table.

    Returns (clean_dataframe, report) where report maps each cleaning step
    to the number of rows it removed.
    """
    report = {"rows_in": len(orders)}
    df = orders.copy()

    # 1. Remove stray spaces from every text column.
    for col in df.columns:
        df[col] = df[col].astype("string").str.strip()

    # 2. Exact duplicate rows.
    before = len(df)
    df = df.drop_duplicates()
    report["removed_exact_duplicates"] = before - len(df)

    # 3. A row without an order id or a product id cannot be used.
    before = len(df)
    df = df.dropna(subset=["order_id", "product_id"])
    df = df[(df["order_id"] != "") & (df["product_id"] != "")]
    report["removed_missing_ids"] = before - len(df)

    # 4. Make text consistent ("ana pop", "ANA POP" -> "Ana Pop").
    df["product_id"] = df["product_id"].str.upper()
    df["customer"] = df["customer"].fillna("Unknown").replace("", "Unknown").str.title()
    df["country"] = df["country"].fillna("Unknown").replace("", "Unknown").str.title()

    # 5. Quantity must be a positive whole number.
    before = len(df)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df = df[df["quantity"].notna() & (df["quantity"] > 0)]
    df["quantity"] = df["quantity"].astype(int)
    report["removed_bad_quantity"] = before - len(df)

    # 6. Dates must be readable; store them all as YYYY-MM-DD.
    before = len(df)
    df["order_date"] = df["order_date"].map(parse_date)
    df = df[df["order_date"].notna()]
    report["removed_bad_date"] = before - len(df)

    # 7. One row per order id (keep the first one we saw).
    before = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    report["removed_repeated_order_id"] = before - len(df)

    # 8. The product must exist in the products table.
    before = len(df)
    df = df[df["product_id"].isin(valid_product_ids)]
    report["removed_unknown_product"] = before - len(df)

    report["rows_out"] = len(df)
    return df.reset_index(drop=True), report


def load_to_sqlite(db_path, products, orders):
    """Create the tables and insert the cleaned data."""
    with sqlite3.connect(db_path) as conn:
        conn.executescript(SCHEMA)
        products.to_sql("products", conn, if_exists="append", index=False)
        orders.to_sql("orders", conn, if_exists="append", index=False)


def main():
    parser = argparse.ArgumentParser(description="Clean order data and load it into SQLite.")
    parser.add_argument("--orders", default="data/orders_raw.csv")
    parser.add_argument("--products", default="data/products.csv")
    parser.add_argument("--db", default="warehouse.db")
    args = parser.parse_args()

    products = pd.read_csv(args.products)
    raw_orders = pd.read_csv(args.orders, dtype=str)

    clean, report = clean_orders(raw_orders, set(products["product_id"]))
    load_to_sqlite(Path(args.db), products, clean)

    print("Cleaning report")
    print("---------------")
    for step, count in report.items():
        print(f"{step:<28}{count:>5}")
    print(f"\nSaved {len(clean)} orders and {len(products)} products to {args.db}")


if __name__ == "__main__":
    main()
