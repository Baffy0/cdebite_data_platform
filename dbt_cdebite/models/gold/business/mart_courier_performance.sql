
{{ config(materialized='table') }}

WITH courier_orders AS (

    SELECT
        courier_id,

        COUNT(DISTINCT order_id) AS total_orders,

        COUNT(DISTINCT CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN order_id
        END) AS completed_orders,

        COUNT(DISTINCT CASE
            WHEN LOWER(TRIM(order_status)) = 'cancelled'
            THEN order_id
        END) AS cancelled_orders,

        AVG(CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN delivery_duration_minutes
        END) AS average_delivery_duration_minutes,

        MIN(CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN delivered_at
        END) AS first_delivery_at,

        MAX(CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN delivered_at
        END) AS last_delivery_at

    FROM {{ ref('fact_orders') }}

    WHERE courier_id IS NOT NULL

    GROUP BY courier_id

),

courier_gps AS (

    SELECT
        courier_id,
        COUNT(*) AS total_gps_pings,
        AVG(speed_kmh) AS average_speed_kmh

    FROM {{ ref('fact_driver_gps_pings') }}

    GROUP BY courier_id

)

SELECT
    c.courier_id,
    c.courier_name,
    c.courier_city,
    c.vehicle_type,

    COALESCE(o.total_orders, 0) AS total_orders,
    COALESCE(o.completed_orders, 0) AS completed_orders,
    COALESCE(o.cancelled_orders, 0) AS cancelled_orders,

    o.average_delivery_duration_minutes,

    COALESCE(g.total_gps_pings, 0) AS total_gps_pings,
    g.average_speed_kmh,

    o.first_delivery_at,
    o.last_delivery_at

FROM {{ ref('dim_couriers') }} c

LEFT JOIN courier_orders o
    ON c.courier_id = o.courier_id

LEFT JOIN courier_gps g
    ON c.courier_id = g.courier_id
