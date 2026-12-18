WITH segmented_customers AS (
    SELECT
        *,
        CASE
            WHEN historical_spend < 100 THEN 'Low Value'
            WHEN historical_spend < 500 THEN 'Medium Value'
            ELSE 'High Value'
        END AS customer_segment
    FROM analytics.customers
)

SELECT
    customer_segment,
    treatment_group,
    COUNT(*) AS total_customers,
    ROUND(SUM(CAST(visited AS INTEGER)) / NULLIF(COUNT(*), 0), 4) AS visit_rate,
    ROUND(SUM(CAST(converted AS INTEGER)) / NULLIF(COUNT(*), 0), 4) AS conversion_rate,
    SUM(post_campaign_spend) AS total_revenue,
    ROUND(AVG(post_campaign_spend), 2) AS revenue_per_customer,
    ROUND(SUM(post_campaign_spend) / NULLIF(SUM(CAST(converted AS INTEGER)), 0), 2) AS revenue_per_purchaser
FROM segmented_customers
GROUP BY customer_segment, treatment_group
ORDER BY customer_segment, revenue_per_customer DESC;