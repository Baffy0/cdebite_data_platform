
{{ config(materialized='table') }}

SELECT
    restaurant_id,
    restaurant_name,
    cuisine_type,
    city AS restaurant_city,
    street_address,
    latitude,
    longitude,
    avg_prep_time_mins,
    is_active,
    created_at AS restaurant_created_at,
    updated_at AS restaurant_updated_at

FROM {{ source('bronze', 'restaurants') }}
