{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'driver_gps_pings')}}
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

    LOWER(NULLIF(TRIM(courier_status), '')) AS courier_status,

    battery_pct

FROM raw_source
