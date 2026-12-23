
{{ config(materialized='table') }}

SELECT
    -- Identifiers
    event_id,
    session_id,
    user_id,
    order_id,
    restaurant_id,

    -- Event details
    event_name,
    event_properties,

    -- Marketing
    promo_code,

    -- Device information
    device_platform,
    app_version,

    -- Geography
    city,

    -- Timestamps
    event_timestamp,
    ingested_at

FROM {{ source('bronze', 'app_events') }}
