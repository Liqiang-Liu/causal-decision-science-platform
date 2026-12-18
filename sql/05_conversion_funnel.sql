WITH classified_customers AS (
    SELECT
        treatment_group,
        CASE
            WHEN converted THEN 'Purchased'
            WHEN visited THEN 'Visited Without Purchase'
            ELSE 'No Visit'
        END AS funnel_category
    FROM analytics.customers
),

funnel_counts AS (
    SELECT
        treatment_group,
        funnel_category,
        COUNT(*) AS customers
    FROM classified_customers
    GROUP BY treatment_group, funnel_category
)

SELECT
    treatment_group,
    funnel_category,
    customers,
    ROUND(
        customers / NULLIF(
            SUM(customers) OVER (PARTITION BY treatment_group),
            0
        ), 4
    ) AS share_of_treatment_group
FROM funnel_counts
ORDER BY treatment_group, customers DESC;