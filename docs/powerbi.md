# Power BI report and model guide

The repository includes [`powerbi/olist_ecommerce_analytics.pbix`](../powerbi/olist_ecommerce_analytics.pbix), built in Power BI Desktop from the pipeline's CSV exports. **Sales & Delivery Overview** leads with cards labelled *Total Product Revenue*, *Orders*, and *Average Review Score*, followed by a titled yearly *Revenue Trend*, *Late Delivery Rate by State*, and an order-status slicer. The slicer filters the KPI cards and revenue trend; the state delivery comparison remains a full-period summary. **Order Details** repeats the KPIs above a titled order-level table with Order ID, Customer State, Order Status, Purchase Date, Product Revenue, Days Late, and Late Delivery Flag. The KPI values currently use implicit aggregations over imported order rows; the average review score card is an unweighted average of nonblank order-level review averages. These are snapshot visuals, not a live database connection.

To refresh the included report, run the pipeline to regenerate `exports/`, then in Power BI Desktop use **Home → Refresh**. The PBIX source queries point to the local `exports` folder used during authoring, so move the project as a folder or update the CSV source paths in Power Query before refreshing from another location. The status slicer on the overview uses the order table, so selecting a status changes the cards and revenue trend. The order table supports inspection, but drill-through navigation has not been configured.

The CSVs can also be used to build an expanded report. The six available analytics relations in PostgreSQL schema `marts` (or as CSV files in `exports/`) are:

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

The report is a portfolio demonstration; it does not yet use a star-schema semantic model or the delivered-only DAX measures above. Product revenue is item-price sum and excludes freight and payment reconciliation adjustments. The detail export includes one row per order, while the state-level delivery visual remains a full-period summary. Future enhancements could add a shared date/status model, delivered-only measures, slicers, and state-to-order drill-through.
