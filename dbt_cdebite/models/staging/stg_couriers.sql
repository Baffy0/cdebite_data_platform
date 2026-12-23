{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'couriers')}}
)


SELECT
    courier_id,

    NULLIF(TRIM(full_name), '') AS full_name,

    NULLIF(TRIM(phone_number), '') AS phone_number,

    NULLIF(TRIM(city), '') AS city,

    LOWER(NULLIF(TRIM(vehicle_type), '')) AS vehicle_type,

    created_at

FROM raw_source
