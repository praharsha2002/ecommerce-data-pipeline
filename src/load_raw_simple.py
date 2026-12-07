"""EC-9: load CSVs into the warehouse's raw schema without Airflow (used by CI).

Creates the same raw tables as the EC-3 Airflow DAGs (all source columns as TEXT
plus _batch_id, _source_file, _loaded_at), so dbt runs unchanged.

Usage:  python src/load_raw_simple.py ci/sample_data
Needs WAREHOUSE_USER and WAREHOUSE_PASSWORD (and optionally WAREHOUSE_HOST/PORT).
"""
import io
import os
import sys
from pathlib import Path

import pandas as pd
import psycopg2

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


def main(data_dir: Path) -> None:
    # Safety: this script DROPS and recreates the raw tables. GitHub Actions sets CI=true;
    # on your laptop it would wipe the full EC-3 data, so refuse unless explicitly allowed.
    if not (os.environ.get("CI") or os.environ.get("ALLOW_RAW_RESET")):
        raise SystemExit("Refusing to replace raw tables outside CI. "
                         "Set ALLOW_RAW_RESET=1 only for a throwaway database.")
    conn = psycopg2.connect(
        host=os.environ.get("WAREHOUSE_HOST", "localhost"),
        port=int(os.environ.get("WAREHOUSE_PORT", "5433")),
        dbname="olist",
        user=os.environ["WAREHOUSE_USER"],
        password=os.environ["WAREHOUSE_PASSWORD"],
    )
    try:
        with conn.cursor() as cur:
            for schema in ("raw", "staging", "marts"):
                cur.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
            for table, file in FILES.items():
                df = pd.read_csv(data_dir / file, dtype=str, encoding="utf-8-sig")
                cols = ", ".join(f'"{c}" TEXT' for c in df.columns)
                cur.execute(f'DROP TABLE IF EXISTS raw."{table}" CASCADE')
                cur.execute(
                    f'CREATE TABLE raw."{table}" ({cols}, _batch_id TEXT NOT NULL, '
                    "_source_file TEXT NOT NULL, _loaded_at TIMESTAMPTZ NOT NULL DEFAULT now())"
                )
                out = df.assign(_batch_id="ci", _source_file=file)
                buffer = io.StringIO()
                out.to_csv(buffer, index=False, header=False)
                buffer.seek(0)
                names = ", ".join(f'"{c}"' for c in out.columns)
                cur.copy_expert(f'COPY raw."{table}" ({names}) FROM STDIN WITH (FORMAT csv)', buffer)
                print(f"raw.{table}: {len(df):,} rows")
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "ci/sample_data"))