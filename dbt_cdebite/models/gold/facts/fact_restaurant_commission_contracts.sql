
{{ config(materialized='table') }}

SELECT
    -- Identifiers
    contract_id,
    restaurant_id,

    -- Restaurant information
    restaurant_name,

    -- Commission and fees
    commission_pct,
    onboarding_fee,

    -- Contract validity
    effective_from,
    effective_to

FROM {{ source('bronze', 'restaurant_commission_contracts') }}
