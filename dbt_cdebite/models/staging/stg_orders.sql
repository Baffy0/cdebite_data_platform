{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'orders')}}
)




SELECT
    order_id,
    user_id,
    restaurant_id,
    courier_id,

    promo_code,

    NULLIF(TRIM(order_status), '') AS order_status,

    delivery_latitude,
    delivery_longitude,

    subtotal_amount,
    delivery_fee,
    discount_amount,
    total_amount,

    placed_at,
    preparing_at,
    picked_up_at,
    delivered_at,
    cancelled_at,
    updated_at

FROM raw_source
