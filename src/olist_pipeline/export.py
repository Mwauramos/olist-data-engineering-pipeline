from pathlib import Path

import psycopg

from olist_pipeline.ingest import database_url

EXPORTS = {
    "daily_sales": "select * from marts.mart_daily_sales order by purchase_date, order_status",
    "delivery_performance": "select * from marts.mart_delivery_performance order by customer_state",
    "orders": "select * from marts.fct_orders order by order_purchase_at",
    "order_items": "select * from marts.fct_order_items order by order_id, order_item_id",
    "calendar": "select * from marts.dim_calendar order by date",
    "order_status": "select * from marts.dim_order_status order by order_status",
}


def export_all(output_dir: Path, url: str | None = None) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    with psycopg.connect(url or database_url()) as conn:
        for name, query in EXPORTS.items():
            destination = output_dir / f"{name}.csv"
            with destination.open("wb") as handle:
                with conn.cursor().copy(f"COPY ({query}) TO STDOUT WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')") as copy:
                    for chunk in copy:
                        handle.write(chunk)
            paths.append(destination)
    return paths


if __name__ == "__main__":
    import os
    for path in export_all(Path(os.environ.get("OLIST_EXPORT_DIR", "exports"))):
        print(f"Exported {path}")
