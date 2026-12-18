select
    review_id,
    order_id,
    nullif(review_score, '')::integer as review_score,
    nullif(review_creation_date, '')::timestamp as review_created_at,
    nullif(review_answer_timestamp, '')::timestamp as review_answered_at
from {{ source('raw', 'order_reviews') }}
