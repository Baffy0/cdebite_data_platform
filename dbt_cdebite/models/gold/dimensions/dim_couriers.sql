
{{ config(materialized='table') }}

SELECT
    courier_id,
    full_name AS courier_name,
    phone_number,
    city AS courier_city,
    vehicle_type,
    created_at AS courier_created_at

FROM {{ source('bronze', 'couriers') }}
