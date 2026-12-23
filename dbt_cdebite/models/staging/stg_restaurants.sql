{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'restaurants')}}
)

SELECT
    restaurant_id,

    NULLIF(TRIM(restaurant_name), '') AS restaurant_name,

    NULLIF(TRIM(cuisine_type), '') AS cuisine_type,

    NULLIF(TRIM(city), '') AS city,

    NULLIF(TRIM(street_address), '') AS street_address,

    latitude,
    longitude,

    avg_prep_time_mins,

    is_active,

    created_at,
    updated_at

FROM raw_source