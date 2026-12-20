# Power BI report and model guide

The repository includes an editable [Power BI Desktop report](../powerbi/olist_ecommerce_analytics.pbix) and a [two page PDF export](../powerbi/olist_ecommerce_analytics.pdf). The report uses the pipeline's CSV outputs imported into Power BI. Run the pipeline first, then refresh the PBIX. Its Power Query sources point to the local `exports` folder used during authoring. When using another project location, update those source paths in Power Query.

## Report pages

**Sales and Delivery Overview** presents product revenue, delivered orders, and average delivered review score. A monthly product revenue line covers January 2017 to August 2018 and marks November 2017 as the peak month. A state bar chart shows the ten highest late delivery rates and the 6.77 percent national reference rate. Product revenue is item price and excludes freight.

**Delivery Insights** repeats the three headline KPIs and compares average review scores for on time and late delivered orders. It also shows late delivery rate, average days versus the estimated delivery date, and the review score gap. The review chart includes delivered order volume in its tooltip.

## Definitions and findings

The delivered order measures filter `orders[order_status]` to `delivered`. This keeps the headline KPIs consistent across both pages. The report shows 13.22 million in product revenue across 96,478 delivered orders, with an average delivered review score of 4.16.

The late delivery rate is 6.77 percent. Alagoas (AL), Maranhão (MA), and Sergipe (SE) have the highest displayed state rates at 21.4 percent, 17.4 percent, and 15.2 percent. On time delivered orders average 4.29 stars; late delivered orders average 2.27 stars, a 2.02 star gap. Delivered orders are 11.88 days early on average relative to their estimated delivery date.

These are descriptive results for the historical dataset. State rates for low volume states may be less stable. The review score gap is an association and does not establish that late delivery alone caused lower scores.

## Pipeline outputs available for further reporting

The pipeline writes six analytics relations to PostgreSQL schema `marts` and CSV files in `exports/`:

1. `dim_calendar`: one row per calendar day across the source period.
2. `dim_order_status`: one row per order status.
3. `fct_orders`: one row per order, for time aware KPIs and order detail.
4. `fct_order_items`: one row per order item, for product and seller detail.
5. `mart_daily_sales`: one row per purchase date and order status.
6. `mart_delivery_performance`: one row per customer state across the historical period.

The current PBIX imports the reporting tables it needs and contains explicit delivered only measures. For a larger semantic model, use one to many, single direction relationships from `dim_calendar[date]` to the relevant fact dates and from `dim_order_status[order_status]` to both facts' status columns. Relate `fct_orders[order_id]` one to many to `fct_order_items[order_id]`. Avoid a direct relationship between the two facts. Use `fct_orders` for date responsive state analysis; `mart_delivery_performance` summarizes the full historical period.

The dashboard is a portfolio report built on a historical snapshot. It is not a live service or a causal evaluation of delivery effects.
