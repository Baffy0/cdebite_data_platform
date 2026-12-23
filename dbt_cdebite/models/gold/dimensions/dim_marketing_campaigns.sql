
{{ config(materialized='table') }}

SELECT
    campaign_promo_id AS campaign_id,
    campaign_name,
    UPPER(TRIM(promo_code)) AS promo_code,
    discount_type,
    discount_value,
    min_order_subtotal,
    target_city,
    start_date AS campaign_start_date,
    end_date AS campaign_end_date,

    CASE
        WHEN CURRENT_DATE() BETWEEN
             CAST(start_date AS DATE) AND CAST(end_date AS DATE)
            THEN TRUE
        ELSE FALSE
    END AS is_campaign_active

FROM {{ source('bronze', 'marketing_campaigns_promo') }}
