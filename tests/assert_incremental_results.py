from math import isclose

import psycopg

from olist_pipeline.ingest import database_url

with psycopg.connect(database_url()) as conn:
    orders = conn.execute("select count(*), sum(order_revenue), sum(freight_total), sum(payment_total) from marts.fct_orders").fetchone()
    delivery = conn.execute("select delivered_orders, late_orders, late_delivery_rate_pct, review_count, average_review_score from marts.mart_delivery_performance where customer_state = 'PR'").fetchone()
    batch_count = conn.execute("select count(*) from raw.ingestion_log where load_mode = 'incremental'").fetchone()[0]

assert orders[0] == 2 and isclose(float(orders[1]), 61.0)
assert isclose(float(orders[2]), 12.0) and isclose(float(orders[3]), 63.0)
assert tuple(map(float, delivery)) == (2.0, 1.0, 50.0, 3.0, 4.0)
assert batch_count == 5
print("Incremental merge verified: two orders, updated revenue/payment/review values, no fan-out.")
