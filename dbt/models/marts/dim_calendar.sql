with limits as (
    select min(order_purchase_at::date) as first_date, max(order_purchase_at::date) as last_date
    from {{ ref('stg_orders') }}
)
select generated_day::date as date
from limits
cross join lateral generate_series(first_date::timestamp, last_date::timestamp, interval '1 day') as generated_day
