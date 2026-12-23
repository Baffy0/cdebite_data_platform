{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'courier_shifts_incentives')}}
)


SELECT
    shift_id,
    courier_id,

    NULLIF(TRIM(city), '') AS city,

    LOWER(NULLIF(TRIM(vehicle_type), '')) AS vehicle_type,

    shift_start_ts,
    shift_end_ts,

    base_hourly_rate,
    peak_bonus_per_order

FROM raw_source
