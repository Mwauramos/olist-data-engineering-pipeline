from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_every_source_has_a_staging_model():
    models = {p.stem for p in (ROOT / "dbt" / "models" / "staging").glob("stg_*.sql")}
    assert {"stg_customers", "stg_orders", "stg_order_items", "stg_order_payments", "stg_order_reviews", "stg_products", "stg_sellers", "stg_category_translation"} <= models


def test_order_fact_uses_preaggregated_intermediate_model():
    sql = (ROOT / "dbt" / "models" / "intermediate" / "int_orders.sql").read_text(encoding="utf-8")
    assert "group by order_id" in sql.lower()
    assert "left join items i using (order_id)" in sql.lower()
    assert "left join payments p using (order_id)" in sql.lower()
    assert "left join reviews r using (order_id)" in sql.lower()


def test_compose_declares_separate_warehouse_and_airflow_metadata_databases():
    compose = (ROOT / "compose.yaml").read_text(encoding="utf-8")
    assert "warehouse-db:" in compose
    assert "airflow-db:" in compose

