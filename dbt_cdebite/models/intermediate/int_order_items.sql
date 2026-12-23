{{
    config(
        materialized='view'
    )
}}

WITH order_items AS (

    SELECT *
    FROM {{ ref('stg_order_items') }}

)

SELECT
    order_id,
    COUNT(order_item_id) AS total_order_items,
    SUM(quantity) AS total_quantity,
    SUM(line_total) AS total_item_value,
    COUNT(DISTINCT item_category) AS distinct_categories

FROM order_items
GROUP BY order_id