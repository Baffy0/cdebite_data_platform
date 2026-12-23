
{{ config(materialized='table') }}

WITH customer_orders AS (

    SELECT
        customer_id,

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
        END) AS total_spend,

        AVG(CASE
            WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN total_amount
        END) AS average_order_value,

        MIN(placed_at) AS first_order_at,
        MAX(placed_at) AS last_order_at

    FROM {{ ref('fact_orders') }}

    GROUP BY customer_id

)

SELECT
    c.customer_id,
    c.customer_name,
    c.customer_city,
    c.account_status,

    COALESCE(o.total_orders, 0) AS total_orders,
    COALESCE(o.completed_orders, 0) AS completed_orders,
    COALESCE(o.cancelled_orders, 0) AS cancelled_orders,

    COALESCE(o.total_spend, 0) AS total_spend,
    o.average_order_value,

    o.first_order_at,
    o.last_order_at,

    CASE
        WHEN COALESCE(o.completed_orders, 0) > 1
            THEN TRUE
        ELSE FALSE
    END AS is_repeat_customer

FROM {{ ref('dim_customers') }} c

LEFT JOIN customer_orders o
    ON c.customer_id = o.customer_id
