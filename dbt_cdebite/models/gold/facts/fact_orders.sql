
{{ config(materialized='table') }}

SELECT
    -- Identifiers
    o.order_id,
    o.user_id AS customer_id,
    o.restaurant_id,
    o.courier_id,
    m.campaign_promo_id AS campaign_id,

    -- Order status
    o.order_status,

    -- Order timestamps
    o.placed_at,
    o.preparing_at,
    o.picked_up_at,
    o.delivered_at,
    o.cancelled_at,

    -- Financial measures
    o.subtotal_amount,
    o.delivery_fee,
    o.discount_amount,
    o.total_amount,

    -- Marketing
    o.promo_code,
    m.campaign_eligibility_status,

    -- Delivery measures
    d.delivery_duration_minutes,
    COALESCE(d.has_gps_tracking, FALSE) AS has_gps_tracking

FROM {{ ref('int_orders_enriched') }} o

LEFT JOIN {{ ref('int_marketing_attribution') }} m
    ON o.order_id = m.order_id

LEFT JOIN {{ ref('int_courier_delivery_metrics') }} d
    ON o.order_id = d.order_id
