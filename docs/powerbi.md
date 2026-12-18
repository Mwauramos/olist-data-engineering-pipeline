# Power BI layer

Load these six relations (PostgreSQL schema `marts`, or the CSV files emitted to `exports/`):

- `dim_calendar`: one row per calendar day across the source period.
- `dim_order_status`: one row per order status.
- `fct_orders`: one row per order, for time-aware KPIs and drill-through.
- `fct_order_items`: one row per order item, for product and seller detail.
- `mart_daily_sales`: one row per purchase date and order status.
- `mart_delivery_performance`: one row per customer state across the full historical period.

Create one-to-many, single-direction relationships from `dim_calendar[date]` to both fact dates (`fct_orders[purchase_date]`, `mart_daily_sales[purchase_date]`), and from `dim_order_status[order_status]` to both facts' `order_status`. Relate `fct_orders[order_id]` one-to-many to `fct_order_items[order_id]`. Avoid a direct relationship between the two facts. A state chart from `mart_delivery_performance` summarizes the full historical period; use `fct_orders` when date-responsive state analysis is required.

Suggested measures:

```DAX
Delivered Product Revenue = CALCULATE(SUM(fct_orders[order_revenue]), KEEPFILTERS(dim_order_status[order_status] = "delivered"))
Delivered Order Count = CALCULATE(DISTINCTCOUNT(fct_orders[order_id]), KEEPFILTERS(dim_order_status[order_status] = "delivered"))
Average Delivered Order Revenue = DIVIDE([Delivered Product Revenue], [Delivered Order Count])
Late Orders = CALCULATE(DISTINCTCOUNT(fct_orders[order_id]), KEEPFILTERS(dim_order_status[order_status] = "delivered"), fct_orders[is_late_delivery] = TRUE())
Late Delivery Rate = DIVIDE([Late Orders], [Delivered Order Count])
Average Review Score = DIVIDE(SUMX(FILTER(fct_orders, fct_orders[order_status] = "delivered"), fct_orders[average_review_score] * fct_orders[review_count]), CALCULATE(SUM(fct_orders[review_count]), KEEPFILTERS(dim_order_status[order_status] = "delivered")))
```

Suggested one-page report: KPI cards for delivered product revenue, delivered orders, late-delivery rate, and review score; monthly delivered product revenue; a status slicer; delivery performance by customer state; and an order detail table with drill-through. Product revenue is item-price sum and excludes freight and payment reconciliation adjustments.

Power BI-ready tables and the model guide are included. A `.pbix` is not included yet because Power BI Desktop still needs to connect after the local Docker warehouse has been initialized. The guide does not claim a report was built before that step.
