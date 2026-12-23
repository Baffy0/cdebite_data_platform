{{
    config(
        materialized='incremental',
        incremental_strategy='merge',
        unique_key='ping_id'
    )
}}




-- Removing dupicated ping IDs


WITH ranked_pings AS (

    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY ping_id
            ORDER BY received_at DESC
        ) AS row_num

    FROM {{ ref('stg_driver_gps_pings') }}

    {% if is_incremental() %}
        WHERE received_at >= (
            SELECT COALESCE(
                MAX(received_at) - INTERVAL 1 DAY,
                TIMESTAMP '1900-01-01 00:00:00'
            )
            FROM {{ this }}
        )
    {% endif %}

)

SELECT
    ping_id,
    courier_id,
    order_id,
    ping_timestamp,
    received_at,
    latitude,
    longitude,
    speed_kmh,
    heading_deg,
    accuracy_m,
    courier_status,
    battery_pct

FROM ranked_pings
WHERE row_num = 1