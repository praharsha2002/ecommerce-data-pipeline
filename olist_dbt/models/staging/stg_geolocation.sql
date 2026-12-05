-- One row per zip-code prefix. EC-1 found 26% duplicate rows, and many
-- coordinates per prefix, so we keep one averaged point per prefix.
select
    lpad(geolocation_zip_code_prefix, 5, '0')   as zip_code_prefix,
    avg(geolocation_lat::numeric)               as latitude,
    avg(geolocation_lng::numeric)               as longitude,
    min(upper(geolocation_state))               as state
from {{ source('raw', 'geolocation') }}
group by 1