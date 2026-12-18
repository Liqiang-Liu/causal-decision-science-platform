SELECT
    COUNT(*) AS total_customers,

    SUM(CAST(visited AS INTEGER)) AS total_visitors,

    SUM(CAST(converted AS INTEGER)) AS total_purchasers,

    ROUND(
        SUM(CAST(visited AS INTEGER)) /
        NULLIF(COUNT(*), 0), 4
    ) AS visit_rate,

    ROUND(
        SUM(CAST(converted AS INTEGER)) /
        NULLIF(COUNT(*), 0), 4
    ) AS conversion_rate,

    ROUND(
        SUM(CAST(converted AS INTEGER)) /
        NULLIF(SUM(CAST(visited AS INTEGER)), 0), 4
    ) AS visitor_conversion_rate,

    SUM(post_campaign_spend) AS total_revenue,

    ROUND(
        SUM(post_campaign_spend) /
        NULLIF(COUNT(*), 0), 2
    ) AS revenue_per_customer,

    ROUND(
        SUM(post_campaign_spend) /
        NULLIF(SUM(CAST(converted AS INTEGER)), 0), 2
    ) AS revenue_per_purchaser

FROM analytics.customers;