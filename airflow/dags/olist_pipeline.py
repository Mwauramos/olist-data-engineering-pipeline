from datetime import datetime, timedelta, timezone
import os
import subprocess
import sys
from pathlib import Path

from airflow.sdk import dag, task

PROJECT = Path("/opt/olist")

def run(command: list[str], env: dict[str, str]) -> None:
    subprocess.run(command, cwd=PROJECT, env=env, check=True)

@dag(dag_id="olist_snapshot_to_warehouse", description="Refresh Olist snapshot, build tested dbt marts, export Power BI tables", schedule=None, start_date=datetime(2025, 1, 1, tzinfo=timezone.utc), catchup=False, default_args={"retries": 1, "retry_delay": timedelta(minutes=2)}, tags=["olist", "warehouse", "dbt"])
def olist_snapshot_to_warehouse():
    @task
    def ingest_snapshot() -> None:
        env = os.environ.copy()
        env["OLIST_RAW_DIR"] = "/opt/olist/data/raw"
        run([sys.executable, "-m", "olist_pipeline.ingest", "--raw-dir", env["OLIST_RAW_DIR"]], env)

    @task
    def transform_and_test() -> None:
        run(["dbt", "build", "--project-dir", "/opt/olist/dbt", "--profiles-dir", "/opt/olist/dbt"], os.environ.copy())

    @task
    def export_powerbi_tables() -> None:
        env = os.environ.copy()
        env["OLIST_EXPORT_DIR"] = "/opt/olist/exports"
        run([sys.executable, "-m", "olist_pipeline.export"], env)

    ingest_snapshot() >> transform_and_test() >> export_powerbi_tables()

olist_snapshot_to_warehouse()

