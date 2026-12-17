from pathlib import Path

import duckdb


def validate_raw_data():
    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"

    checks = {
        "Expected record count": """
            SELECT ABS(COUNT(*) - 64000)
            FROM raw.customers
        """,

        "Duplicate or missing row identifiers": """
            SELECT COUNT(*) - COUNT(DISTINCT customer_row_id)
            FROM raw.customers
        """,

        "Missing values": """
            SELECT COUNT(*)
            FROM raw.customers
            WHERE customer_row_id IS NULL
               OR recency IS NULL
               OR history_segment IS NULL
               OR history IS NULL
               OR mens IS NULL
               OR womens IS NULL
               OR zip_code IS NULL
               OR newbie IS NULL
               OR channel IS NULL
               OR segment IS NULL
               OR visit IS NULL
               OR conversion IS NULL
               OR spend IS NULL
        """,

        "Invalid binary values": """
            SELECT COUNT(*)
            FROM raw.customers
            WHERE mens NOT IN (0, 1)
               OR womens NOT IN (0, 1)
               OR newbie NOT IN (0, 1)
               OR visit NOT IN (0, 1)
               OR conversion NOT IN (0, 1)
        """,

        "Invalid numerical values": """
            SELECT COUNT(*)
            FROM raw.customers
            WHERE recency NOT BETWEEN 1 AND 12
               OR history < 0
               OR spend < 0
               OR NOT isfinite(history)
               OR NOT isfinite(spend)
        """,

        "Invalid categorical values": """
            SELECT COUNT(*)
            FROM raw.customers
            WHERE zip_code NOT IN ('Surburban', 'Urban', 'Rural')
               OR channel NOT IN ('Web', 'Phone', 'Multichannel')
               OR segment NOT IN (
                   'No E-Mail',
                   'Mens E-Mail',
                   'Womens E-Mail'
               )
        """,

        "Conversion-spending inconsistency": """
            SELECT COUNT(*)
            FROM raw.customers
            WHERE (conversion = 1 AND spend <= 0)
               OR (conversion = 0 AND spend > 0)
        """,

        "Visit-conversion inconsistency": """
            SELECT COUNT(*)
            FROM raw.customers
            WHERE conversion > visit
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
            f"Raw data validation failed: {failed_checks}"
        )

    print("\nAll raw data validation checks passed.")


if __name__ == "__main__":
    validate_raw_data()