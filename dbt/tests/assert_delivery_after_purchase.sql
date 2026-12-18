select order_id
from {{ ref('fct_orders') }}
where order_status = 'delivered'
  and delivered_to_customer_at is not null
  and order_purchase_at is not null
  and delivered_to_customer_at < order_purchase_at
