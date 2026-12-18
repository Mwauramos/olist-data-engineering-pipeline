select
    o.order_id, o.customer_id, c.customer_unique_id, c.customer_state,
    o.order_status, o.order_purchase_at, o.order_purchase_at::date as purchase_date,
    o.order_approved_at, o.delivered_to_carrier_at,
    o.delivered_to_customer_at, o.estimated_delivery_at,
    o.order_revenue, o.freight_total, o.item_count,
    o.payment_total, o.payment_count, o.average_review_score,
    o.review_count, o.days_late,
    (o.days_late > 0) as is_late_delivery
from {{ ref('int_orders') }} o
join {{ ref('stg_customers') }} c using (customer_id)
