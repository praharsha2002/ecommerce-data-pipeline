"""EC-3: full refresh of the small reference tables.

Products, sellers, categories and zip-code locations aren't tied to a month,
so each run replaces them completely (TRUNCATE + COPY in one transaction).
"""
from datetime import datetime

from airflow.sdk import dag, task

from raw_loader import load_tables, read_source

REFERENCE_TABLES = ["products", "sellers", "category_translation", "geolocation"]


@dag(
    schedule="@weekly",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["ec-3", "ingestion"],
)
def ec3_load_reference():

    @task
    def full_refresh(ds=None) -> dict:
        frames = {t: read_source(t) for t in REFERENCE_TABLES}
        return load_tables(frames, batch_id=f"full-{ds}", mode="full_refresh")

    full_refresh()


ec3_load_reference()