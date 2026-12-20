# Olist Data Engineering Pipeline

A reproducible warehouse pipeline for the Olist Brazilian E-Commerce dataset. It focuses on engineering the path from raw files to trusted analytics: Python ingestion, PostgreSQL, dbt transformations and tests, Airflow orchestration, and Power BI-ready outputs.

> The source is a historical snapshot, not a live transaction feed. Full snapshot refresh is the default. A keyed incremental merge mode is included for simulated/new batches; it is not CDC or a claim that Olist supplied live transactions.

## Deliverables

- **Ingestion:** validates nine CSV schemas, hashes files, loads raw tables transactionally, and records row counts and provenance.
- **Incremental batches:** keyed tables support repeatable insert/update merges; keyless geolocation is deliberately snapshot-only.
- **Warehouse:** separate `raw`, `staging`, `intermediate`, and `marts` schemas.
- **Transformations:** typed dbt staging views, order-level aggregation, order and item facts, daily sales and delivery marts.
- **Data quality:** dbt uniqueness, null, accepted-value and relationship checks plus SQL assertions on grain, amounts, and delivery timing.
- **Orchestration:** a manually triggered Airflow DAG runs ingestion → dbt build/tests → Power BI CSV exports.
- **Analytics:** six Power BI-ready analytics tables, a Power BI Desktop report, and a model/measures guide in [`docs/powerbi.md`](docs/powerbi.md).

## Data and licensing

Obtain the nine CSVs from the [Olist dataset page](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place them in `data/raw/`. Raw files are gitignored and are not redistributed. The dataset mirror identifies the license as CC BY-NC-SA 4.0; read [`DATA_SOURCE.md`](DATA_SOURCE.md) and check the current source terms before use. Commercial reuse is restricted by that license. The local copy used during development was already present in the separate Olist analytics project and is excluded from Git.

## Run on Windows with Docker Desktop

Docker Desktop with Docker Compose v2 is needed for PostgreSQL and Airflow. The [official Airflow Docker quick start](https://airflow.apache.org/docs/apache-airflow/stable/howto/docker-compose/) is for local learning and exploration, not a production-secured deployment.

1. Install and start Docker Desktop.
2. Confirm the nine CSV files are in `data/raw/` (the local working copy has them already).
3. In this folder, start the services:

   ```powershell
   docker compose up --build -d
   ```

4. Open [http://localhost:8080](http://localhost:8080). The local username is `airflow`; read its generated password with:

   ```powershell
   docker compose exec airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated
   ```

5. Airflow creates new DAGs in a paused state. Unpause `olist_snapshot_to_warehouse` once in the UI (or run `docker compose exec airflow airflow dags unpause olist_snapshot_to_warehouse`), then trigger it. It validates and loads the source, builds and tests dbt models, then writes CSVs to `exports/`.
   For a simulated keyed batch, place its CSVs under `data/incoming/` and trigger with this JSON configuration (include only the tables that have batch files):

   ```json
   {"mode":"incremental","tables":["customers","orders","order_items","order_payments","order_reviews"]}
   ```

   Incremental merges update matching primary keys and insert new ones. Do not include `geolocation`; that source has no stable row key and is loaded as a snapshot.
6. The warehouse is PostgreSQL on `localhost:5433`, database/user/password `olist` / `olist` / `olist`. Airflow metadata runs in a separate PostgreSQL service.

Stop services and preserve data with `docker compose down`. `docker compose down --volumes` deletes both local databases and Airflow metadata.

## Run Python checks

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
```

To load the raw tables directly after starting PostgreSQL:

```powershell
$env:WAREHOUSE_DATABASE_URL = "postgresql://olist:olist@localhost:5433/olist"
.\.venv\Scripts\python.exe -m olist_pipeline.ingest --raw-dir data/raw
```

## Model design and definitions

The order fact is one row per order. Item revenue, payments, and reviews are aggregated independently before joining order headers to avoid one-to-many fan-out. Product revenue is item-price sum; freight and payment totals are separate. See [`docs/architecture.md`](docs/architecture.md) and [`docs/data_dictionary.md`](docs/data_dictionary.md).

## Power BI

Open the [two page Power BI report PDF](powerbi/olist_ecommerce_analytics.pdf) or download the [editable PBIX file](powerbi/olist_ecommerce_analytics.pbix). The report uses the pipeline's imported CSV outputs. Run the pipeline first, then refresh the report; when using a different project location, update the CSV paths in Power Query.

**Sales and Delivery Overview** shows monthly product revenue from January 2017 to August 2018, delivered order KPIs, and the top ten state late delivery rates against the national average. **Delivery Insights** compares review scores for on time and late delivered orders and shows late delivery rate, average days versus the estimated delivery date, and the review score gap. The measures explicitly filter to delivered orders, so the headline KPIs reconcile across both pages. Product revenue excludes freight.

The report highlights 13.22 million in product revenue across 96,478 delivered orders, a 6.77 percent late delivery rate, and average review scores of 4.29 for on time orders and 2.27 for late orders. The state comparison identifies Alagoas, Maranhão, and Sergipe among the highest late rate states. These are descriptive results from the historical Olist dataset; state rates may be less stable where order counts are small, and the review score difference is an association rather than proof of causation. The loaded tables, measures, and report scope are documented in [`docs/powerbi.md`](docs/powerbi.md).

## Limitations

This is a local portfolio implementation, not a production service. The Compose setup uses local development credentials and Airflow's simple auth manager. Do not expose its ports publicly. The incremental mode is demonstrated with synthetic test batches; it does not turn the fixed Olist snapshot into live orders. CDC, cloud deployment, production secret management and slowly changing dimensions are out of scope. Geolocation is stored raw but not joined into marts until a defensible postal-code aggregation rule is defined.



