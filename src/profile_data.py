"""
EC-1: Profile the 9 Olist CSV files before building anything.

What it checks:
  1. Table overview  - rows, columns, duplicate rows, nulls per column
  2. Key checks      - is each table's primary key really unique?
  3. Orphan checks   - does every foreign key point to a row that exists?
  4. Coverage        - date range, orders per month, order status mix
  5. Customer IDs    - customer_id vs customer_unique_id (the Olist trap)

Run from the repo folder:   python src\\profile_data.py
Output: printed to screen AND saved to reports/data_profile.md
"""
from pathlib import Path

import pandas as pd

# Paths are built from this file's location, so the script works
# no matter which folder you run it from.
REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "raw"
REPORT = REPO / "reports" / "data_profile.md"

# Short name -> file name in data/raw
FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

# What we EXPECT to be unique in each table. The profile tests these guesses.
PRIMARY_KEYS = {
    "orders": ["order_id"],
    "order_items": ["order_id", "order_item_id"],
    "payments": ["order_id", "payment_sequential"],
    "reviews": ["review_id"],
    "customers": ["customer_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "category_translation": ["product_category_name"],
    # geolocation has no key: many rows per zip prefix
}

# (child table, child column, parent table, parent column)
FOREIGN_KEYS = [
    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "product_id", "products", "product_id"),
    ("order_items", "seller_id", "sellers", "seller_id"),
    ("payments", "order_id", "orders", "order_id"),
    ("reviews", "order_id", "orders", "order_id"),
    ("orders", "customer_id", "customers", "customer_id"),
    ("products", "product_category_name", "category_translation", "product_category_name"),
]

lines = []  # the report, built up line by line


def out(text=""):
    """Print a line and also keep it for the saved report."""
    print(text)
    lines.append(text)


def load_all():
    """Read every CSV as text. Stop with a clear message if any file is missing."""
    missing = [f for f in FILES.values() if not (RAW / f).exists()]
    if missing:
        raise SystemExit(
            f"Missing {len(missing)} file(s) in {RAW}:\n  - "
            + "\n  - ".join(missing)
            + "\nDownload the Olist dataset from Kaggle and unzip all 9 CSVs there."
        )
    # dtype=str keeps zip codes like 01310 intact. encoding='utf-8-sig'
    # removes a hidden byte-order mark some exports put on the first header.
    return {
        name: pd.read_csv(RAW / file, dtype=str, encoding="utf-8-sig")
        for name, file in FILES.items()
    }


def table_overview(dfs):
    out("## 1. Table overview\n")
    out("| Table | Rows | Columns | Fully duplicate rows |")
    out("|---|---:|---:|---:|")
    for name, df in dfs.items():
        out(f"| {name} | {len(df):,} | {df.shape[1]} | {df.duplicated().sum():,} |")
    out("\n**Columns with nulls:**\n")
    for name, df in dfs.items():
        nulls = df.isna().sum()
        for col, n in nulls[nulls > 0].items():
            out(f"- {name}.{col}: {n:,} ({n / len(df):.1%})")
    out()


def key_checks(dfs):
    out("## 2. Primary key checks\n")
    out("| Table | Key | Duplicate keys | Unique? |")
    out("|---|---|---:|---|")
    for name, key in PRIMARY_KEYS.items():
        dupes = dfs[name].duplicated(subset=key).sum()
        verdict = "yes" if dupes == 0 else "**NO**"
        out(f"| {name} | {' + '.join(key)} | {dupes:,} | {verdict} |")
    out()


def orphan_checks(dfs):
    out("## 3. Orphan checks (foreign key -> parent)\n")
    out("| Child column | Parent | Orphan values | Null (not counted) |")
    out("|---|---|---:|---:|")
    for child, ccol, parent, pcol in FOREIGN_KEYS:
        child_vals = dfs[child][ccol]
        nulls = child_vals.isna().sum()
        # .dropna(): a missing value is "unknown", not a broken link
        values = set(child_vals.dropna())
        parent_vals = set(dfs[parent][pcol].dropna())
        orphans = len(values - parent_vals)
        out(f"| {child}.{ccol} | {parent}.{pcol} | {orphans:,} | {nulls:,} |")
    out()


def coverage(dfs):
    out("## 4. Coverage\n")
    orders = dfs["orders"]
    ts = pd.to_datetime(orders["order_purchase_timestamp"], errors="coerce")
    out(f"- First order: {ts.min()}")
    out(f"- Last order:  {ts.max()}")
    out("\n**Orders per month:**\n")
    out("| Month | Orders |")
    out("|---|---:|")
    for month, n in ts.dt.to_period("M").value_counts().sort_index().items():
        out(f"| {month} | {n:,} |")
    out("\n**Order status mix:**\n")
    out("| Status | Orders | Share |")
    out("|---|---:|---:|")
    counts = orders["order_status"].value_counts()
    for status, n in counts.items():
        out(f"| {status} | {n:,} | {n / len(orders):.1%} |")
    out()


def customer_ids(dfs):
    out("## 5. customer_id vs customer_unique_id\n")
    cust = dfs["customers"]
    merged = dfs["orders"].merge(cust, on="customer_id", how="left")
    orders_per_person = merged.groupby("customer_unique_id")["order_id"].nunique()
    people = len(orders_per_person)
    repeaters = (orders_per_person >= 2).sum()
    out(f"- Distinct customer_id:        {cust['customer_id'].nunique():,}")
    out(f"- Distinct customer_unique_id: {cust['customer_unique_id'].nunique():,}")
    out(f"- People with 2+ orders:       {repeaters:,} ({repeaters / people:.2%} of {people:,} buyers)")
    out("- Repeat rate if you wrongly use customer_id: 0% (each customer_id has exactly one order)")
    out()


def main():
    dfs = load_all()
    out("# Olist data profile (EC-1)\n")
    table_overview(dfs)
    key_checks(dfs)
    orphan_checks(dfs)
    coverage(dfs)
    customer_ids(dfs)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSaved report to {REPORT}")


if __name__ == "__main__":
    main()