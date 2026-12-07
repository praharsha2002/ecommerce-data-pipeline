"""EC-8: build a local copy of the S3 data lake, ready to upload.

Creates data/lake/ with two zones:
  raw/<table>/<file>.csv          exact copies of the 9 source files (landing zone)
  curated/<table>/...parquet      typed, columnar Parquet files for Athena
                                  (orders and order_items partitioned by purchase_year)

Re-running deletes data/lake first, so the result is always the same (idempotent).
"""
import shutil
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "raw"
LAKE = REPO / "data" / "lake"

FILES = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

# Columns to convert from text to real types (everything else stays text)
TIMESTAMPS = {
    "orders": ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
               "order_delivered_customer_date", "order_estimated_delivery_date"],
    "order_items": ["shipping_limit_date"],
    "reviews": ["review_creation_date", "review_answer_timestamp"],
}
NUMBERS = {
    "order_items": ["order_item_id", "price", "freight_value"],
    "payments": ["payment_sequential", "payment_installments", "payment_value"],
    "reviews": ["review_score"],
    "products": ["product_name_lenght", "product_description_lenght", "product_photos_qty",
                 "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"],
    "geolocation": ["geolocation_lat", "geolocation_lng"],
}


def read_typed(table: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / FILES[table], dtype=str, encoding="utf-8-sig")
    for col in TIMESTAMPS.get(table, []):
        df[col] = pd.to_datetime(df[col])
    for col in NUMBERS.get(table, []):
        df[col] = pd.to_numeric(df[col])
    return df


def main() -> None:
    if LAKE.exists():
        shutil.rmtree(LAKE)                       # start clean: idempotent rebuild

    orders = read_typed("orders")
    order_year = orders.set_index("order_id")["order_purchase_timestamp"].dt.year

    for table, file in FILES.items():
        # 1) raw zone: an exact copy, one folder per table
        raw_dir = LAKE / "raw" / table
        raw_dir.mkdir(parents=True)
        shutil.copy2(RAW / file, raw_dir / file)

        # 2) curated zone: typed Parquet, one folder per table
        df = orders if table == "orders" else read_typed(table)
        out = LAKE / "curated" / table
        partition = None
        if table == "orders":
            df = df.assign(purchase_year=df["order_purchase_timestamp"].dt.year)
            partition = ["purchase_year"]
        elif table == "order_items":
            df = df.assign(purchase_year=df["order_id"].map(order_year))
            partition = ["purchase_year"]

        if partition:
            df.to_parquet(out, partition_cols=partition, index=False,
                          coerce_timestamps="ms", allow_truncated_timestamps=True)
        else:
            out.mkdir(parents=True)
            df.to_parquet(out / f"{table}.parquet", index=False,
                          coerce_timestamps="ms", allow_truncated_timestamps=True)
        print(f"{table:22s} {len(df):>9,} rows")

    raw_mb = sum(f.stat().st_size for f in (LAKE / "raw").rglob("*") if f.is_file()) / 1e6
    cur_mb = sum(f.stat().st_size for f in (LAKE / "curated").rglob("*") if f.is_file()) / 1e6
    print(f"\nraw zone:     {raw_mb:6.1f} MB (CSV)")
    print(f"curated zone: {cur_mb:6.1f} MB (Parquet)")
    print(f"Lake ready at {LAKE}")


if __name__ == "__main__":
    main()