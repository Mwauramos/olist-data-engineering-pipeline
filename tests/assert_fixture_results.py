from math import isclose

import psycopg

from olist_pipeline.ingest import database_url

with psycopg.connect(database_url()) as conn:
    order = conn.execute("select count(*), sum(order_revenue), sum(freight_total), sum(payment_total), avg(average_review_score), max(days_late) from marts.fct_orders").fetchone()
    items = conn.execute("select count(*) from marts.fct_order_items").fetchone()[0]
    delivery = conn.execute("select delivered_orders, late_orders, late_delivery_rate_pct, average_days_late, review_count, average_review_score from marts.mart_delivery_performance where customer_state = 'PR'").fetchone()
    load_count = conn.execute("select count(*) from raw.ingestion_log").fetchone()[0]

assert order[0] == 1 and isclose(float(order[1]), 50.0) and isclose(float(order[2]), 10.0)
assert isclose(float(order[3]), 50.0) and isclose(float(order[4]), 4.5) and order[5] == 1
assert items == 2
assert tuple(map(float, delivery)) == (1.0, 1.0, 100.0, 1.0, 2.0, 4.5)
assert load_count == 9
print("Fixture marts verified: order revenue 50, freight 10, payments 50, two item rows, late rate 100%; rerun log has nine unique snapshots.")

