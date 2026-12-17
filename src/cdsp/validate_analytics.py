from pathlib import Path

import duckdb


def validate_analytics_data():
    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"

    checks = {
        "Record count reconciliation": """
            SELECT ABS(
                (SELECT COUNT(*) FROM raw.customers) -
                (SELECT COUNT(*) FROM analytics.customers)
            )
        """,

        "Duplicate or missing row identifiers": """
            SELECT COUNT(*) - COUNT(DISTINCT customer_row_id)
            FROM analytics.customers
        """,

        "Raw-to-analytical reconciliation": """
            SELECT COUNT(*)
            FROM raw.customers AS r
            FULL OUTER JOIN analytics.customers AS a
                ON r.customer_row_id = a.customer_row_id
            WHERE r.customer_row_id IS NULL
               OR a.customer_row_id IS NULL
               OR a.recency_months IS DISTINCT FROM r.recency
               OR a.history_segment IS DISTINCT FROM r.history_segment
               OR a.historical_spend IS DISTINCT FROM
                  CAST(r.history AS DECIMAL(12, 2))
               OR a.purchased_mens IS DISTINCT FROM CAST(r.mens AS BOOLEAN)
               OR a.purchased_womens IS DISTINCT FROM CAST(r.womens AS BOOLEAN)
               OR a.geography IS DISTINCT FROM
                  CASE
                      WHEN r.zip_code = 'Surburban' THEN 'Suburban'
                      ELSE r.zip_code
                  END
               OR a.is_new_customer IS DISTINCT FROM CAST(r.newbie AS BOOLEAN)
               OR a.purchase_channel IS DISTINCT FROM r.channel
               OR a.treatment_group IS DISTINCT FROM r.segment
               OR a.visited IS DISTINCT FROM CAST(r.visit AS BOOLEAN)
               OR a.converted IS DISTINCT FROM CAST(r.conversion AS BOOLEAN)
               OR a.post_campaign_spend IS DISTINCT FROM
                  CAST(r.spend AS DECIMAL(12, 2))
        """,

        "Invalid geographic categories": """
            SELECT COUNT(*)
            FROM analytics.customers
            WHERE geography IS NULL
               OR geography NOT IN ('Suburban', 'Urban', 'Rural')
        """,

        "Historical spending category inconsistency": """
            SELECT COUNT(*)
            FROM analytics.customers
            WHERE history_segment IS DISTINCT FROM
                CASE
                    WHEN historical_spend < 100 THEN '1) $0 - $100'
                    WHEN historical_spend < 200 THEN '2) $100 - $200'
                    WHEN historical_spend < 350 THEN '3) $200 - $350'
                    WHEN historical_spend < 500 THEN '4) $350 - $500'
                    WHEN historical_spend < 750 THEN '5) $500 - $750'
                    WHEN historical_spend < 1000 THEN '6) $750 - $1,000'
                    WHEN historical_spend >= 1000 THEN '7) $1,000 +'
                END
        """
    }

    failed_checks = []

    with duckdb.connect(str(db_path), read_only=True) as con:
        for check_name, query in checks.items():

            violations = con.execute(query).fetchone()[0]

            if violations == 0:
                print(f"PASS: {check_name}")
            else:
                print(f"FAIL: {check_name} ({violations} violations)")
                failed_checks.append(check_name)

    if failed_checks:
        raise ValueError(
            f"Analytical data validation failed: {failed_checks}"
        )

    print("\nAll analytical data validation checks passed.")


if __name__ == "__main__":
    validate_analytics_data()