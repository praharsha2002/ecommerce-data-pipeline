-- One row per seller, with map coordinates from the cleaned geolocation.
select
    s.seller_id        as seller_key,
    s.zip_code_prefix,
    s.city,
    s.state,
    g.latitude,
    g.longitude
from {{ ref('stg_sellers') }} as s
left join {{ ref('stg_geolocation') }} as g using (zip_code_prefix)