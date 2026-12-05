"""EC-3: load orders and their related rows into raw, one month per run.

The Olist data covers Sep 2016 - Oct 2018. Airflow "replays" that history:
catchup=True creates one run per month (logical dates 2016-09-01 ... 2018-10-01),
and each run loads only the orders purchased in the month of its logical date.

Re-running a month deletes that month's batch and loads it again,
so the result is always the same (idempotent).
"""
from datetime import datetime, timedelta

import pandas as pd
from airflow.sdk import dag, task

from raw_loader import load_tables, read_source


@dag(
    schedule="@monthly",
    start_date=datetime(2016, 9, 1),
    end_date=datetime(2018, 10, 31),
    catchup=True,          # create a run for every past month
    max_active_runs=1,     # one month at a time, oldest first
    tags=["ec-3", "ingestion"],
)
def ec3_load_orders():

    @task
    def load_month(logical_date=None) -> dict:
        # The batch is the calendar month of the run's logical date
        start = datetime(logical_date.year, logical_date.month, 1)
        end = (start + timedelta(days=32)).replace(day=1)   # first day of next month
        batch_id = start.strftime("%Y-%m")

        # 1) this month's orders, chosen by purchase time
        orders = read_source("orders")
        purchased = pd.to_datetime(orders["order_purchase_timestamp"])
        orders = orders[(purchased >= start) & (purchased < end)]
        order_ids = set(orders["order_id"])

        # 2) rows that belong to those orders
        frames = {
            "orders": orders,
            "customers": read_source("customers").query("customer_id in @orders.customer_id"),
            "order_items": read_source("order_items").query("order_id in @order_ids"),
            "payments": read_source("payments").query("order_id in @order_ids"),
            "reviews": read_source("reviews").query("order_id in @order_ids"),
        }
        print(f"Window {start:%Y-%m-%d} to {end:%Y-%m-%d}: {len(orders):,} orders")
        return load_tables(frames, batch_id, mode="replace_batch")

    load_month()


ec3_load_orders()