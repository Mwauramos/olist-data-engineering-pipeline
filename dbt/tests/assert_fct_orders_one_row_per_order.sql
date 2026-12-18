-- Grain guard: item and payment totals must be aggregated to order grain before joining.
select order_id
from {{ ref('fct_orders') }}
group by order_id
having count(*) <> 1
