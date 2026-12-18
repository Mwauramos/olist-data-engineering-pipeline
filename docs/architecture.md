# Architecture and design decisions

```mermaid
flowchart LR
 A[Olist CSV snapshot] -->|Python validates headers, hashes and row counts| B[(PostgreSQL raw schema)]
 B -->|dbt staging views| C[Typed staging]
 C -->|Aggregate items, payments and reviews separately| D[Order-grain intermediate]
 D --> E[(PostgreSQL marts)]
 C --> F[Order-item mart]
 G[Airflow DAG] --> A
 G --> B
 G --> C
 G --> E
 E --> H[Power BI and CSV exports]
```

## Grain and fan-out prevention

`fct_orders` has one row per order. Items, payment records, and reviews are aggregated independently to order grain, then joined to order headers. This prevents one-to-many joins from multiplying financial measures. `fct_order_items` retains one row per order item.

## Refresh and idempotence

The source is a licensed historical snapshot, not a live API. Each file is checked against its expected header and hashed with SHA-256. Snapshot mode stages and replaces each source table transactionally, preserving table identities used by dbt views. `raw.ingestion_log` records file hash, input row count, and load mode. Keyed tables also support incremental batches: new keys insert and matching keys update. Geolocation has no stable unique row key, so it is snapshot-only. Synthetic batch fixtures demonstrate insert/update behavior; the source itself remains historical, not live.

## Failure handling

Missing files, changed headers, malformed CSV, or duplicate declared keys fail ingestion. dbt tests run in the same build and prevent exports when a check fails. Airflow logs each task's output and failure status.

## Environments and boundaries

Compose uses separate PostgreSQL databases for analytics and Airflow metadata. Sample credentials and Airflow's simple auth are local demo settings, never expose these ports publicly. Raw values are preserved as text; dbt casts them into analytical types. CDC, production secrets, cloud storage, slowly changing dimensions, and live transactions are out of scope. Geolocation is preserved in raw but not joined into marts until a defensible postal-code aggregation rule is chosen. Product revenue, freight, and payment totals are intentionally separate measures.
