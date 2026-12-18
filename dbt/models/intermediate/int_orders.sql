with items as (
    select order_id, sum(item_price) as order_revenue, sum(freight_value) as freight_total,
           count(*) as item_count
    from {{ ref('stg_order_items') }} group by order_id
), payments as (
    select order_id, sum(payment_value) as payment_total,
           count(*) as payment_count
    from {{ ref('stg_order_payments') }} group by order_id
), reviews as (
    select order_id, avg(review_score)::numeric(4,2) as average_review_score,
           count(*) as review_count
    from {{ ref('stg_order_reviews') }} group by order_id
)
select o.order_id, o.customer_id, o.order_status, o.order_purchase_at,
       o.order_approved_at, o.delivered_to_carrier_at,
       o.delivered_to_customer_at, o.estimated_delivery_at,
       i.order_revenue, i.freight_total, coalesce(i.item_count, 0) as item_count,
       p.payment_total, coalesce(p.payment_count, 0) as payment_count,
       r.average_review_score, coalesce(r.review_count, 0) as review_count,
       case when o.delivered_to_customer_at is not null and o.estimated_delivery_at is not null
            then (o.delivered_to_customer_at::date - o.estimated_delivery_at::date) end as days_late
from {{ ref('stg_orders') }} o
left join items i using (order_id)
left join payments p using (order_id)
left join reviews r using (order_id)
