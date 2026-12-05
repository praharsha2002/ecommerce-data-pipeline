"""EC-3 helpers: load Olist CSVs into the warehouse's raw schema.

Raw-layer rules:
  * every source column is stored as TEXT, exactly as in the file
  * three audit columns are added: _batch_id, _source_file, _loaded_at
  * every load runs inside ONE transaction: all tables land, or none do
"""
import io
from pathlib import Path

import pandas as pd
from airflow.providers.postgres.hooks.postgres import PostgresHook

RAW_DIR = Path("/opt/airflow/data/raw")
CONN_ID = "warehouse"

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


def read_source(table: str) -> pd.DataFrame:
    """Read one CSV as text. utf-8-sig drops a hidden BOM at the start of a file."""
    return pd.read_csv(RAW_DIR / FILES[table], dtype=str, encoding="utf-8-sig")


def ensure_table(cur, table: str, columns: list[str]) -> None:
    """Create raw.<table> on first use: source columns + audit columns."""
    source_cols = ", ".join(f'"{c}" TEXT' for c in columns)
    cur.execute(
        f'CREATE TABLE IF NOT EXISTS raw."{table}" ('
        f"{source_cols}, "
        "_batch_id TEXT NOT NULL, "
        "_source_file TEXT NOT NULL, "
        "_loaded_at TIMESTAMPTZ NOT NULL DEFAULT now())"
    )


def ensure_audit_table(cur) -> None:
    cur.execute(
        "CREATE TABLE IF NOT EXISTS raw._load_audit ("
        "table_name TEXT NOT NULL, "
        "batch_id TEXT NOT NULL, "
        "rows_loaded INTEGER NOT NULL, "
        "loaded_at TIMESTAMPTZ NOT NULL DEFAULT now(), "
        "PRIMARY KEY (table_name, batch_id))"
    )


def copy_rows(cur, table: str, df: pd.DataFrame, batch_id: str) -> int:
    """Bulk-load a DataFrame with COPY (much faster than row-by-row INSERTs)."""
    out = df.assign(_batch_id=batch_id, _source_file=FILES[table])
    buffer = io.StringIO()
    out.to_csv(buffer, index=False, header=False)   # empty cells become NULL
    buffer.seek(0)
    cols = ", ".join(f'"{c}"' for c in out.columns)
    sql = f'COPY raw."{table}" ({cols}) FROM STDIN WITH (FORMAT csv)'
    if hasattr(cur, "copy_expert"):          # psycopg2 driver
        cur.copy_expert(sql, buffer)
    else:                                    # psycopg 3 driver
        with cur.copy(sql) as copy:
            copy.write(buffer.getvalue())
    return len(df)


def record_audit(cur, table: str, batch_id: str, rows: int) -> None:
    """One audit row per table per batch. Re-running a batch overwrites its row."""
    cur.execute(
        "INSERT INTO raw._load_audit (table_name, batch_id, rows_loaded) "
        "VALUES (%s, %s, %s) "
        "ON CONFLICT (table_name, batch_id) "
        "DO UPDATE SET rows_loaded = EXCLUDED.rows_loaded, loaded_at = now()",
        (table, batch_id, rows),
    )


def load_tables(frames: dict[str, pd.DataFrame], batch_id: str, mode: str) -> dict[str, int]:
    """Load several tables in ONE transaction.

    mode="replace_batch": delete this batch's rows, then insert (incremental tables)
    mode="full_refresh":  empty the whole table, then insert (reference tables)
    Either way, running the same load twice gives the same result: idempotent.
    """
    hook = PostgresHook(postgres_conn_id=CONN_ID)
    conn = hook.get_conn()
    counts = {}
    try:
        with conn.cursor() as cur:
            ensure_audit_table(cur)
            for table, df in frames.items():
                ensure_table(cur, table, list(df.columns))
                if mode == "full_refresh":
                    cur.execute(f'TRUNCATE raw."{table}"')
                    cur.execute("DELETE FROM raw._load_audit WHERE table_name = %s", (table,))
                else:
                    cur.execute(f'DELETE FROM raw."{table}" WHERE _batch_id = %s', (batch_id,))
                counts[table] = copy_rows(cur, table, df, batch_id)
                record_audit(cur, table, batch_id, counts[table])
        conn.commit()
    except Exception:
        conn.rollback()   # nothing half-loaded is ever left behind
        raise
    finally:
        conn.close()
    for table, n in counts.items():
        print(f"raw.{table}: {n:,} rows (batch {batch_id})")
    return counts