{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'app_events')}}
)



SELECT
    event_id,
    session_id,
    user_id,
    order_id,
    restaurant_id,

    LOWER(NULLIF(TRIM(event_name), '')) AS event_name,

    event_timestamp,
    ingested_at,

    UPPER(NULLIF(TRIM(promo_code), '')) AS promo_code,

    LOWER(NULLIF(TRIM(device_platform), '')) AS device_platform,

    NULLIF(TRIM(app_version), '') AS app_version,

    NULLIF(TRIM(city), '') AS city,

    event_properties

FROM raw_source
