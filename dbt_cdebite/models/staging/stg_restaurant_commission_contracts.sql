{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'restaurant_commission_contracts')}}
)




SELECT
    contract_id,
    restaurant_id,

    NULLIF(TRIM(restaurant_name), '') AS restaurant_name,

    commission_pct,
    onboarding_fee,

    effective_from,
    effective_to

FROM raw_source
