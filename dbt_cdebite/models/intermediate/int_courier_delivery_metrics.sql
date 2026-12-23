
{{
    config(
        materialized='view'
    )
}}

WITH orders AS (

    SELECT
        order_id,
        user_id,
        restaurant_id,
        courier_id,
        order_status,
        customer_city,
        restaurant_city,
        courier_city,
        vehicle_type,
        placed_at,
        preparing_at,
        picked_up_at,
        delivered_at,
        cancelled_at,
        subtotal_amount,
        delivery_fee,
        discount_amount,
        total_amount

    FROM {{ ref('int_orders_enriched') }}

),

gps_summary AS (

    SELECT
        order_id,

        -- GPS tracking volume
        COUNT(ping_id) AS total_gps_pings,

        COUNT(DISTINCT courier_id) AS gps_couriers,

        -- GPS tracking timestamps
        MIN(ping_timestamp) AS first_gps_ping,
        MAX(ping_timestamp) AS last_gps_ping,

        -- GPS activity by courier status
        SUM(
            CASE
                WHEN courier_status = 'delivering' THEN 1
                ELSE 0
            END
        ) AS delivering_gps_pings,

        SUM(
            CASE
                WHEN courier_status = 'delivered' THEN 1
                ELSE 0
            END
        ) AS delivered_gps_pings,

        -- Courier movement statistics
        ROUND(AVG(speed_kmh), 2) AS average_speed_kmh,
        ROUND(MAX(speed_kmh), 2) AS maximum_speed_kmh,

        ROUND(AVG(accuracy_m), 2) AS average_gps_accuracy_m,

        ROUND(AVG(battery_pct), 2) AS average_battery_pct

    FROM {{ ref('int_driver_gps_pings') }}

    GROUP BY order_id

)

SELECT

    -- Order identifiers
    o.order_id,
    o.user_id,
    o.restaurant_id,
    o.courier_id,

    -- Location and courier information
    o.customer_city,
    o.restaurant_city,
    o.courier_city,
    o.vehicle_type,

    -- Order information
    o.order_status,
    o.placed_at,
    o.preparing_at,
    o.picked_up_at,
    o.delivered_at,
    o.cancelled_at,

    o.subtotal_amount,
    o.delivery_fee,
    o.discount_amount,
    o.total_amount,

    -- Delivery duration in minutes
    CASE
        WHEN o.picked_up_at IS NOT NULL
         AND o.delivered_at IS NOT NULL
         AND o.delivered_at >= o.picked_up_at
        THEN ROUND(
            (
                unix_timestamp(o.delivered_at)
                - unix_timestamp(o.picked_up_at)
            ) / 60.0,
            2
        )
        ELSE NULL
    END AS delivery_duration_minutes,

    -- GPS coverage
    CASE
        WHEN g.order_id IS NOT NULL THEN TRUE
        ELSE FALSE
    END AS has_gps_tracking,

    -- GPS tracking metrics
    COALESCE(g.total_gps_pings, 0) AS total_gps_pings,

    COALESCE(g.gps_couriers, 0) AS gps_couriers,

    g.first_gps_ping,
    g.last_gps_ping,

    -- GPS tracking duration
    CASE
        WHEN g.first_gps_ping IS NOT NULL
         AND g.last_gps_ping IS NOT NULL
        THEN ROUND(
            (
                unix_timestamp(g.last_gps_ping)
                - unix_timestamp(g.first_gps_ping)
            ) / 60.0,
            2
        )
        ELSE NULL
    END AS gps_tracking_duration_minutes,

    COALESCE(g.delivering_gps_pings, 0)
        AS delivering_gps_pings,

    COALESCE(g.delivered_gps_pings, 0)
        AS delivered_gps_pings,

    -- Courier movement metrics
    g.average_speed_kmh,
    g.maximum_speed_kmh,
    g.average_gps_accuracy_m,
    g.average_battery_pct

FROM orders o

LEFT JOIN gps_summary g
    ON o.order_id = g.order_id
