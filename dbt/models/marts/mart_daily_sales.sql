select
    purchase_date,
    order_status,
    count(*) as order_count,
    count(*) filter (where order_revenue is not null) as orders_with_item_revenue,
    sum(order_revenue) as product_revenue,
    sum(freight_total) as freight_revenue,
    avg(order_revenue) as average_order_product_revenue,
    count(*) filter (where is_late_delivery) as late_delivered_orders
from {{ ref('fct_orders') }}
group by purchase_date, order_status
