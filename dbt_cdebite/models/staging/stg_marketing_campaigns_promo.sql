{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'marketing_campaigns_promo')}}
)


SELECT
    campaign_promo_id,

    NULLIF(TRIM(campaign_name), '') AS campaign_name,

    UPPER(NULLIF(TRIM(promo_code), '')) AS promo_code,

    LOWER(NULLIF(TRIM(discount_type), '')) AS discount_type,

    discount_value,
    min_order_subtotal,

    start_date,
    end_date,

    NULLIF(TRIM(target_city), '') AS target_city

FROM raw_source
