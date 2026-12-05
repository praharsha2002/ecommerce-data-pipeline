-- One row per review + order. EC-1 found review_id alone is NOT unique,
-- so the key combines both columns.
select
    md5(review_id || '|' || order_id)       as review_key,
    review_id,
    order_id,
    review_score::numeric::int              as review_score,
    review_comment_title                    as comment_title,
    review_comment_message                  as comment_message,
    review_creation_date::timestamp         as created_at,
    review_answer_timestamp::timestamp      as answered_at
from {{ source('raw', 'reviews') }}