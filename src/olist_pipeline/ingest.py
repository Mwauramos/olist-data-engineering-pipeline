from __future__ import annotations

import argparse
import csv
import hashlib
import os
from pathlib import Path
from typing import Iterable

import psycopg
from psycopg import sql

# Source columns are deliberately kept as text in the raw layer. Parsing and
# business rules belong in dbt, where malformed values can be tested visibly.
TABLES = {
    "customers": ("olist_customers_dataset.csv", ("customer_id", "customer_unique_id", "customer_zip_code_prefix", "customer_city", "customer_state"), ("customer_id",)),
    "geolocation": ("olist_geolocation_dataset.csv", ("geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state"), ()),
    "order_items": ("olist_order_items_dataset.csv", ("order_id", "order_item_id", "product_id", "seller_id", "shipping_limit_date", "price", "freight_value"), ("order_id", "order_item_id")),
    "order_payments": ("olist_order_payments_dataset.csv", ("order_id", "payment_sequential", "payment_type", "payment_installments", "payment_value"), ("order_id", "payment_sequential")),
    "order_reviews": ("olist_order_reviews_dataset.csv", ("review_id", "order_id", "review_score", "review_comment_title", "review_comment_message", "review_creation_date", "review_answer_timestamp"), ("review_id", "order_id")),
    "orders": ("olist_orders_dataset.csv", ("order_id", "customer_id", "order_status", "order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"), ("order_id",)),
    "products": ("olist_products_dataset.csv", ("product_id", "product_category_name", "product_name_lenght", "product_description_lenght", "product_photos_qty", "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"), ("product_id",)),
    "sellers": ("olist_sellers_dataset.csv", ("seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"), ("seller_id",)),
    "category_translation": ("product_category_name_translation.csv", ("product_category_name", "product_category_name_english"), ("product_category_name",)),
}


def database_url() -> str:
    return os.environ.get("WAREHOUSE_DATABASE_URL", "postgresql://olist:olist@localhost:5433/olist")


def inspect_csv(path: Path, expected: Iterable[str]) -> tuple[int, str]:
    digest = hashlib.sha256()
    with path.open("rb") as raw:
        for chunk in iter(lambda: raw.read(1024 * 1024), b""):
            digest.update(chunk)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if tuple(header or ()) != tuple(expected):
            raise ValueError(f"Unexpected header in {path.name}: {header}")
        rows = sum(1 for row in reader if any(value != "" for value in row))
    return rows, digest.hexdigest()


def create_raw_schema(conn: psycopg.Connection) -> None:
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")
    conn.execute("""CREATE TABLE IF NOT EXISTS raw.ingestion_log (
        table_name text NOT NULL, source_file text NOT NULL, sha256 text NOT NULL,
        row_count bigint NOT NULL, load_mode text NOT NULL DEFAULT 'snapshot',
        loaded_at timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY (table_name, sha256)
    )""")
    conn.execute("ALTER TABLE raw.ingestion_log ADD COLUMN IF NOT EXISTS load_mode text NOT NULL DEFAULT 'snapshot'")
    for name, (_, columns, keys) in TABLES.items():
        cols = [sql.Identifier(c) + sql.SQL(" text") for c in columns]
        if keys:
            cols.append(sql.SQL("PRIMARY KEY ({})").format(sql.SQL(", ").join(map(sql.Identifier, keys))))
        conn.execute(sql.SQL("CREATE TABLE IF NOT EXISTS raw.{} ({})").format(sql.Identifier(name), sql.SQL(", ").join(cols)))


def load_table(conn: psycopg.Connection, raw_dir: Path, name: str, mode: str = "snapshot") -> dict[str, object]:
    filename, columns, keys = TABLES[name]
    if mode == "incremental" and not keys:
        raise ValueError(f"Incremental loading is unsupported for raw.{name}: no stable unique key is defined")
    path = raw_dir / filename
    if not path.is_file():
        raise FileNotFoundError(f"Missing required source file: {path}")
    rows, digest = inspect_csv(path, columns)
    create_raw_schema(conn)
    # Build a fresh table in the same transaction. Readers never see a partial load.
    temp_name = f"_load_{name}"
    col_defs = [sql.Identifier(c) + sql.SQL(" text") for c in columns]
    if keys:
        col_defs.append(sql.SQL("PRIMARY KEY ({})").format(sql.SQL(", ").join(map(sql.Identifier, keys))))
    conn.execute(sql.SQL("CREATE TEMP TABLE {} ({}) ON COMMIT DROP").format(sql.Identifier(temp_name), sql.SQL(", ").join(col_defs)))
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)  # Header was validated by inspect_csv.
        with conn.cursor().copy(sql.SQL("COPY pg_temp.{} ({}) FROM STDIN").format(sql.Identifier(temp_name), sql.SQL(", ").join(map(sql.Identifier, columns)))) as copy:
            for row in reader:
                if any(value != "" for value in row):
                    copy.write_row(row)
    cols = sql.SQL(", ").join(map(sql.Identifier, columns))
    if mode == "snapshot":
        conn.execute(sql.SQL("TRUNCATE TABLE raw.{}").format(sql.Identifier(name)))
        conn.execute(sql.SQL("INSERT INTO raw.{} ({}) SELECT {} FROM pg_temp.{}").format(sql.Identifier(name), cols, cols, sql.Identifier(temp_name)))
    else:
        conflict_keys = sql.SQL(", ").join(map(sql.Identifier, keys))
        updates = sql.SQL(", ").join(
            sql.SQL("{} = EXCLUDED.{}").format(sql.Identifier(column), sql.Identifier(column))
            for column in columns if column not in keys
        )
        conn.execute(
            sql.SQL("INSERT INTO raw.{} ({}) SELECT {} FROM pg_temp.{} WHERE true ON CONFLICT ({}) DO UPDATE SET {}").format(
                sql.Identifier(name), cols, cols, sql.Identifier(temp_name), conflict_keys, updates
            )
        )
    conn.execute(
        "INSERT INTO raw.ingestion_log(table_name, source_file, sha256, row_count, load_mode) VALUES (%s, %s, %s, %s, %s) ON CONFLICT (table_name, sha256) DO UPDATE SET row_count = EXCLUDED.row_count, load_mode = EXCLUDED.load_mode, loaded_at = now()",
        (name, filename, digest, rows, mode),
    )
    return {"table": name, "rows": rows, "sha256": digest, "file": filename, "mode": mode}


def selected_table_names(selected: Iterable[str] | None) -> list[str]:
    names = list(dict.fromkeys(TABLES if selected is None else selected))
    unknown = set(names) - set(TABLES)
    if unknown:
        raise ValueError(f"Unknown raw tables: {sorted(unknown)}")
    return names


def ingest(raw_dir: Path, selected: Iterable[str] | None = None, url: str | None = None, mode: str = "snapshot") -> list[dict[str, object]]:
    if mode not in {"snapshot", "incremental"}:
        raise ValueError(f"Unsupported load mode: {mode}")
    if mode == "incremental" and selected is None:
        raise ValueError("Incremental mode requires explicit --table selections; geolocation has no stable key")
    names = selected_table_names(selected)
    unsupported = [name for name in names if mode == "incremental" and not TABLES[name][2]]
    if unsupported:
        raise ValueError(f"Incremental loading is unsupported for tables without a stable key: {unsupported}")
    result = []
    with psycopg.connect(url or database_url()) as conn:
        create_raw_schema(conn)
        for name in names:
            with conn.transaction():
                result.append(load_table(conn, raw_dir, name, mode=mode))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and load Olist CSV snapshots into PostgreSQL raw schema")
    parser.add_argument("--raw-dir", type=Path, default=Path(os.environ.get("OLIST_RAW_DIR", "data/raw")))
    parser.add_argument("--table", action="append", choices=TABLES, help="Load one table (repeatable); default loads all")
    parser.add_argument("--mode", choices=("snapshot", "incremental"), default="snapshot")
    args = parser.parse_args()
    for item in ingest(args.raw_dir, args.table, mode=args.mode):
        print(f"Loaded raw.{item['table']} ({item['mode']}): {item['rows']:,} rows sha256={item['sha256']}")


if __name__ == "__main__":
    main()




