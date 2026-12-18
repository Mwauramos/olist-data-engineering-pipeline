select
    customer_state,
    count(*) as delivered_orders,
    count(*) filter (where is_late_delivery) as late_orders,
    round(100.0 * count(*) filter (where is_late_delivery) / nullif(count(*), 0), 2) as late_delivery_rate_pct,
    round(avg(days_late) filter (where is_late_delivery), 2) as average_days_late,
    sum(review_count) as review_count,
    round(sum(average_review_score * review_count) / nullif(sum(review_count), 0), 2) as average_review_score
from {{ ref('fct_orders') }}
where order_status = 'delivered'
group by customer_state
