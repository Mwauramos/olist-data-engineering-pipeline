# Data dictionary

## Raw schema

Nine source CSVs are loaded as text columns in `raw`: customers, geolocation, order_items, order_payments, order_reviews, orders, products, sellers, and category_translation. Source files and columns are declared in `src/olist_pipeline/ingest.py`.

## Analytics relations

| Relation | Grain | Purpose |
|---|---|---|
| `marts.fct_orders` | One row per order | Customer, status, purchase/delivery timestamps, item revenue, freight, payment total, review average, lateness |
| `marts.fct_order_items` | One row per order item | Product/category and seller/state attributes with item price and freight |
| `marts.mart_daily_sales` | Purchase date × order status | Order counts, item product revenue, freight, average order product revenue |
| `marts.mart_delivery_performance` | Customer state | Delivered and late counts/rate, mean days late, review count and mean review score |
| `marts.dim_calendar` | Calendar day | Complete daily date spine across the data period |
| `marts.dim_order_status` | Order status | Shared slicer dimension for order facts and daily sales |

`order_revenue` is the sum of item prices and is NULL where an order has no item records. `payment_total` is the sum of payment rows. They can differ and remain separate. `days_late` is actual delivery date minus estimated delivery date; positive means late.
