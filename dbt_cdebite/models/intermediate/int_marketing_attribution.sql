
{{ config(materialized='view') }}

WITH order_events AS (

    SELECT
        order_id,
        MAX(event_timestamp) AS order_placed_event_timestamp,
        MAX(UPPER(TRIM(promo_code))) AS event_promo_code,
        COUNT(*) AS order_placed_event_count

    FROM {{ source('bronze', 'app_events') }}

    WHERE event_name = 'order_placed'
      AND order_id IS NOT NULL

    GROUP BY order_id

),

campaigns AS (

    SELECT
        campaign_promo_id,
        campaign_name,
        UPPER(TRIM(promo_code)) AS promo_code,
        discount_type,
        discount_value,
        min_order_subtotal,
        target_city,
        start_date,
        end_date

    FROM {{ source('bronze', 'marketing_campaigns_promo') }}

),

attribution AS (

    SELECT
        -- Order identifiers
        o.order_id,
        o.user_id,
        o.restaurant_id,
        o.courier_id,

        -- Geographic information
        o.customer_city,
        o.restaurant_city,
        o.courier_city,

        -- Order information
        o.placed_at,
        o.subtotal_amount,
        o.discount_amount,
        o.total_amount,
        UPPER(TRIM(o.promo_code)) AS promo_code,

        -- App event information
        oe.event_promo_code,
        oe.order_placed_event_timestamp,
        COALESCE(
            oe.order_placed_event_count, 0
        ) AS order_placed_event_count,

        -- Campaign information
        c.campaign_promo_id,
        c.campaign_name,
        c.discount_type,
        c.discount_value,
        c.min_order_subtotal,
        c.target_city,
        c.start_date AS campaign_start_date,
        c.end_date AS campaign_end_date,

        -- Promo attribution
        CASE
            WHEN o.promo_code IS NULL
                THEN 'No promo code'
            WHEN c.campaign_promo_id IS NOT NULL
                THEN 'Attributed to campaign'
            ELSE 'Unmatched promo code'
        END AS attribution_status,

        -- Campaign city eligibility
        CASE
            WHEN c.campaign_promo_id IS NOT NULL
             AND UPPER(TRIM(c.target_city)) = 'ALL'
                THEN TRUE

            WHEN c.campaign_promo_id IS NOT NULL
             AND UPPER(TRIM(c.target_city)) =
                 UPPER(TRIM(o.restaurant_city))
                THEN TRUE

            ELSE FALSE
        END AS campaign_city_eligible,

        -- Campaign date eligibility
        CASE
            WHEN c.campaign_promo_id IS NOT NULL
             AND o.placed_at >= c.start_date
             AND o.placed_at < DATE_ADD(c.end_date, 1)
                THEN TRUE

            ELSE FALSE
        END AS campaign_date_eligible

    FROM {{ ref('int_orders_enriched') }} o

    LEFT JOIN order_events oe
        ON o.order_id = oe.order_id

    LEFT JOIN campaigns c
        ON UPPER(TRIM(o.promo_code)) = c.promo_code

)

SELECT
    *,

    -- Final campaign eligibility classification
    CASE
        WHEN attribution_status = 'Attributed to campaign'
         AND campaign_city_eligible
         AND campaign_date_eligible
            THEN 'Eligible campaign order'

        WHEN attribution_status = 'No promo code'
            THEN 'Organic or no-promo order'

        WHEN attribution_status = 'Unmatched promo code'
            THEN 'Unknown promo code'

        ELSE 'Campaign eligibility issue'
    END AS campaign_eligibility_status

FROM attribution
