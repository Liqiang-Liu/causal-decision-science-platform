WITH segment_revenue AS (
    SELECT
        history_segment,
        COUNT(*) AS total_customers,
        SUM(post_campaign_spend) AS total_revenue
    FROM analytics.customers
    GROUP BY history_segment
)

SELECT
    history_segment,
    total_customers,
    total_revenue,
    ROUND(
        total_customers / NULLIF(SUM(total_customers) OVER (), 0),
        4
    ) AS customer_share,
    ROUND(
        total_revenue / NULLIF(SUM(total_revenue) OVER (), 0),
        4
    ) AS revenue_share,
    ROUND(
        SUM(total_revenue) OVER (
            ORDER BY history_segment DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) / NULLIF(SUM(total_revenue) OVER (), 0),
        4
    ) AS cumulative_revenue_share
FROM segment_revenue
ORDER BY history_segment DESC;