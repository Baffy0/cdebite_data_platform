
{{ config(materialized='table') }}

WITH campaign_orders AS (

    SELECT
        campaign_id,

        COUNT(DISTINCT order_id) AS total_attributed_orders,

        COUNT(DISTINCT CASE
            WHEN campaign_eligibility_status = 'Eligible campaign order'
            THEN order_id
        END) AS eligible_orders,

        COUNT(DISTINCT CASE
            WHEN campaign_eligibility_status = 'Campaign eligibility issue'
            THEN order_id
        END) AS ineligible_orders,

        SUM(total_amount) AS total_order_value,
        SUM(discount_amount) AS total_discounts,

        AVG(total_amount) AS average_order_value

    FROM {{ ref('fact_orders') }}

    WHERE campaign_id IS NOT NULL

    GROUP BY campaign_id

)

SELECT
    c.campaign_id,
    c.campaign_name,
    c.promo_code,
    c.discount_type,
    c.discount_value,
    c.target_city,

    COALESCE(o.total_attributed_orders, 0)
        AS total_attributed_orders,

    COALESCE(o.eligible_orders, 0) AS eligible_orders,
    COALESCE(o.ineligible_orders, 0) AS ineligible_orders,

    COALESCE(o.total_order_value, 0) AS total_order_value,
    COALESCE(o.total_discounts, 0) AS total_discounts,
    o.average_order_value,

    c.campaign_start_date,
    c.campaign_end_date

FROM {{ ref('dim_marketing_campaigns') }} c

LEFT JOIN campaign_orders o
    ON c.campaign_id = o.campaign_id
