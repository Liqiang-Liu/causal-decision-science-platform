CREATE OR REPLACE TABLE analytics.customers AS

SELECT
    customer_row_id,

    CAST(recency AS INTEGER) AS recency_months,

    history_segment,

    CAST(history AS DECIMAL(12, 2)) AS historical_spend,

    CAST(mens AS BOOLEAN) AS purchased_mens,

    CAST(womens AS BOOLEAN) AS purchased_womens,

    CASE
        WHEN zip_code = 'Surburban' THEN 'Suburban'
        ELSE zip_code
    END AS geography,

    CAST(newbie AS BOOLEAN) AS is_new_customer,

    channel AS purchase_channel,

    segment AS treatment_group,

    CAST(visit AS BOOLEAN) AS visited,

    CAST(conversion AS BOOLEAN) AS converted,

    CAST(spend AS DECIMAL(12, 2)) AS post_campaign_spend

FROM raw.customers;