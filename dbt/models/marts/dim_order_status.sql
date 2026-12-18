select distinct order_status
from {{ ref('stg_orders') }}
where order_status is not null
