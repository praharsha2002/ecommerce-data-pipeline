"""EC-2: prove the platform works.

Task 1 lists the raw CSV files Airflow can see.
Task 2 connects to the warehouse and lists its schemas.
"""
from datetime import datetime
from pathlib import Path

from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.sdk import dag, task

RAW_DIR = Path("/opt/airflow/data/raw")


@dag(
    schedule=None,                 # run only when triggered by hand (for now)
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["ec-2", "setup"],
)
def ec2_check_platform():

    @task
    def list_raw_files() -> int:
        files = sorted(p.name for p in RAW_DIR.glob("*.csv"))
        for name in files:
            print("found:", name)
        if len(files) != 9:
            raise ValueError(f"Expected 9 CSV files, found {len(files)}")
        return len(files)

    @task
    def check_warehouse(n_files: int) -> list[str]:
        hook = PostgresHook(postgres_conn_id="warehouse")
        rows = hook.get_records(
            "SELECT schema_name FROM information_schema.schemata "
            "WHERE schema_name IN ('raw', 'staging', 'marts') ORDER BY 1"
        )
        schemas = [r[0] for r in rows]
        print(f"{n_files} files ready; warehouse schemas: {schemas}")
        if schemas != ["marts", "raw", "staging"]:
            raise ValueError(f"Missing schemas, found {schemas}")
        return schemas

    check_warehouse(list_raw_files())


ec2_check_platform()