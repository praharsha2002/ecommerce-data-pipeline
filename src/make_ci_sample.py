"""EC-9: create a small, consistent sample of the Olist data for CI.

GitHub Actions can't use data/raw (it's not in Git, and it's 126 MB), so CI runs
the whole pipeline on a 1,000-order sample that keeps every relationship intact:
every item's product and seller, every order's customer, payments and reviews.

Usage:  python src/make_ci_sample.py      Output: ci/sample_data/*.csv (commit these)
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "raw"
OUT = REPO / "ci" / "sample_data"
N_ORDERS = 1000
SEED = 42                     # same seed = same sample every time (reproducible)


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(RAW / name, dtype=str, encoding="utf-8-sig")


def main() -> None:
    orders = read("olist_orders_dataset.csv").sample(n=N_ORDERS, random_state=SEED)
    ids = set(orders["order_id"])

    customers = read("olist_customers_dataset.csv")
    customers = customers[customers["customer_id"].isin(orders["customer_id"])]
    items = read("olist_order_items_dataset.csv")
    items = items[items["order_id"].isin(ids)]
    payments = read("olist_order_payments_dataset.csv")
    payments = payments[payments["order_id"].isin(ids)]
    reviews = read("olist_order_reviews_dataset.csv")
    reviews = reviews[reviews["order_id"].isin(ids)]
    products = read("olist_products_dataset.csv")
    products = products[products["product_id"].isin(items["product_id"])]
    sellers = read("olist_sellers_dataset.csv")
    sellers = sellers[sellers["seller_id"].isin(items["seller_id"])]
    translation = read("product_category_name_translation.csv")          # tiny: keep all

    # geolocation: only zip prefixes we need, at most 3 rows each (keeps the file small)
    zips = set(customers["customer_zip_code_prefix"]) | set(sellers["seller_zip_code_prefix"])
    geo = read("olist_geolocation_dataset.csv")
    geo = geo[geo["geolocation_zip_code_prefix"].isin(zips)]
    geo = geo.groupby("geolocation_zip_code_prefix").head(3)

    OUT.mkdir(parents=True, exist_ok=True)
    tables = {
        "olist_orders_dataset.csv": orders,
        "olist_customers_dataset.csv": customers,
        "olist_order_items_dataset.csv": items,
        "olist_order_payments_dataset.csv": payments,
        "olist_order_reviews_dataset.csv": reviews,
        "olist_products_dataset.csv": products,
        "olist_sellers_dataset.csv": sellers,
        "olist_geolocation_dataset.csv": geo,
        "product_category_name_translation.csv": translation,
    }
    for name, df in tables.items():
        df.to_csv(OUT / name, index=False)
        print(f"{name:40s} {len(df):>6,} rows")


if __name__ == "__main__":
    main()