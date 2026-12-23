
{{ config(materialized='table') }}

WITH restaurant_orders AS (

    SELECT
        restaurant_id,

        COUNT(DISTINCT order_id) AS total_orders,

        COUNT(DISTINCT CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN order_id
        END) AS completed_orders,

        COUNT(DISTINCT CASE
            WHEN LOWER(TRIM(order_status)) = 'cancelled'
            THEN order_id
        END) AS cancelled_orders,

        SUM(CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN total_amount
            ELSE 0
        END) AS total_revenue,

        AVG(CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN total_amount
        END) AS average_order_value,

        AVG(CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN delivery_duration_minutes
        END) AS average_delivery_duration_minutes,

        MIN(placed_at) AS first_order_at,
        MAX(placed_at) AS last_order_at

    FROM {{ ref('fact_orders') }}

    GROUP BY restaurant_id

)

SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.cuisine_type,
    r.restaurant_city,
    r.is_active,

    COALESCE(o.total_orders, 0) AS total_orders,
    COALESCE(o.completed_orders, 0) AS completed_orders,
    COALESCE(o.cancelled_orders, 0) AS cancelled_orders,

    COALESCE(o.total_revenue, 0) AS total_revenue,
    o.average_order_value,
    o.average_delivery_duration_minutes,

    o.first_order_at,
    o.last_order_at

FROM {{ ref('dim_restaurants') }} r

LEFT JOIN restaurant_orders o
    ON r.restaurant_id = o.restaurant_id
