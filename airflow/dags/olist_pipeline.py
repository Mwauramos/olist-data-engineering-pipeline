from datetime import datetime, timedelta, timezone
import os
import subprocess
import sys
from pathlib import Path

from airflow.sdk import dag, get_current_context, task

PROJECT = Path("/opt/olist")

def run(command: list[str], env: dict[str, str]) -> None:
    subprocess.run(command, cwd=PROJECT, env=env, check=True)

@dag(dag_id="olist_snapshot_to_warehouse", description="Refresh Olist snapshots or merge a keyed batch, build tested dbt marts, export Power BI tables", schedule=None, start_date=datetime(2025, 1, 1, tzinfo=timezone.utc), catchup=False, default_args={"retries": 1, "retry_delay": timedelta(minutes=2)}, tags=["olist", "warehouse", "dbt"])
def olist_snapshot_to_warehouse():
    @task
    def ingest_batch() -> None:
        config = (get_current_context()["dag_run"].conf or {})
        mode = config.get("mode", "snapshot")
        if mode not in {"snapshot", "incremental"}:
            raise ValueError("DAG run config mode must be 'snapshot' or 'incremental'")
        tables = config.get("tables")
        if tables is not None and (not isinstance(tables, list) or not all(isinstance(name, str) for name in tables)):
            raise ValueError("DAG run config 'tables' must be a list of table names")
        if mode == "incremental" and not tables:
            raise ValueError("Incremental runs require an explicit tables list")
        raw_dir = "/opt/olist/data/raw" if mode == "snapshot" else "/opt/olist/data/incoming"
        env = os.environ.copy()
        env["OLIST_RAW_DIR"] = raw_dir
        command = [sys.executable, "-m", "olist_pipeline.ingest", "--raw-dir", raw_dir, "--mode", mode]
        for table in tables or []:
            command.extend(["--table", table])
        run(command, env)

    @task
    def transform_and_test() -> None:
        run(["dbt", "build", "--project-dir", "/opt/olist/dbt", "--profiles-dir", "/opt/olist/dbt"], os.environ.copy())

    @task
    def export_powerbi_tables() -> None:
        env = os.environ.copy()
        env["OLIST_EXPORT_DIR"] = "/opt/olist/exports"
        run([sys.executable, "-m", "olist_pipeline.export"], env)

    ingest_batch() >> transform_and_test() >> export_powerbi_tables()

olist_snapshot_to_warehouse()
