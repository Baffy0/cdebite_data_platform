{{
    config(
        materialized='view'
    )
}}

WITH disputes AS (

    SELECT
        ticket_id,
        order_id,
        reason,
        refund_amount,
        status AS refund_status,
        created_at AS ticket_created_at
    FROM {{ ref('stg_support_refund_disputes') }}

),

orders AS (

    SELECT
        order_id,
        user_id,
        restaurant_id,
        courier_id,
        order_status,
        subtotal_amount,
        delivery_fee,
        discount_amount,
        total_amount,
        placed_at
    FROM {{ ref('stg_orders') }}

),

payment_summary AS (

    SELECT
        order_id,

        COUNT(*) AS total_payment_attempts,

        SUM(CASE
            WHEN payment_status = 'succeeded' THEN 1
            ELSE 0
        END) AS successful_payment_attempts,

        SUM(CASE
            WHEN payment_status = 'failed' THEN 1
            ELSE 0
        END) AS failed_payment_attempts,

        SUM(CASE
            WHEN payment_status = 'succeeded' THEN amount
            ELSE 0
        END) AS successful_payment_amount,

        SUM(CASE
            WHEN payment_status = 'failed' THEN amount
            ELSE 0
        END) AS failed_payment_amount

    FROM {{ ref('stg_payments') }}
    GROUP BY order_id

)

SELECT
    d.ticket_id,
    d.order_id,
    d.reason,
    d.refund_status,
    d.refund_amount,
    d.ticket_created_at,

    o.user_id,
    o.restaurant_id,
    o.courier_id,
    o.order_status,
    o.subtotal_amount,
    o.delivery_fee,
    o.discount_amount,
    o.total_amount,
    o.placed_at AS order_placed_at,

    COALESCE(p.total_payment_attempts, 0) AS total_payment_attempts,
    COALESCE(p.successful_payment_attempts, 0) AS successful_payment_attempts,
    COALESCE(p.failed_payment_attempts, 0) AS failed_payment_attempts,
    COALESCE(p.successful_payment_amount, 0) AS successful_payment_amount,
    COALESCE(p.failed_payment_amount, 0) AS failed_payment_amount

FROM disputes d

LEFT JOIN orders o
    ON d.order_id = o.order_id

LEFT JOIN payment_summary p
    ON d.order_id = p.order_id