select order_id
from {{ ref('fct_orders') }}
where order_revenue < 0 or freight_total < 0 or payment_total < 0
