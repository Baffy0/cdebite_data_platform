{{ config(materialized='view') }}


WITH orders AS (

    SELECT *
    FROM {{ ref('stg_orders') }}

),

users AS (

    SELECT
        user_id,
        full_name AS customer_name,
        city AS customer_city,
        account_status AS customer_account_status
    FROM {{ ref('stg_users') }}

),

restaurants AS (

    SELECT
        restaurant_id,
        restaurant_name,
        cuisine_type,
        city AS restaurant_city,
        is_active AS restaurant_is_active
    FROM {{ ref('stg_restaurants') }}

),

couriers AS (

    SELECT
        courier_id,
        full_name AS courier_name,
        vehicle_type,
        city AS courier_city
    FROM {{ ref('stg_couriers') }}

)

SELECT
    o.order_id,
    o.user_id,
    o.restaurant_id,
    o.courier_id,

    o.promo_code,
    o.order_status,

    o.delivery_latitude,
    o.delivery_longitude,

    o.subtotal_amount,
    o.delivery_fee,
    o.discount_amount,
    o.total_amount,

    o.placed_at,
    o.preparing_at,
    o.picked_up_at,
    o.delivered_at,
    o.cancelled_at,
    o.updated_at,

    u.customer_name,
    u.customer_city,
    u.customer_account_status,

    r.restaurant_name,
    r.cuisine_type,
    r.restaurant_city,
    r.restaurant_is_active,

    c.courier_name,
    c.vehicle_type,
    c.courier_city

FROM orders o

LEFT JOIN users u
    ON o.user_id = u.user_id

LEFT JOIN restaurants r
    ON o.restaurant_id = r.restaurant_id

LEFT JOIN couriers c
    ON o.courier_id = c.courier_id