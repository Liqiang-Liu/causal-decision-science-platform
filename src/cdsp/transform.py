from pathlib import Path

import duckdb


def transform_customers():
    # Define project paths
    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"
    sql_path = project_root / "sql" / "02_transform_customers.sql"

    # Read the SQL transformation script
    transformation_sql = sql_path.read_text(encoding="utf-8-sig")

    with duckdb.connect(str(db_path)) as con:

        # Execute transformations
        con.execute(transformation_sql)

        # Check record counts
        raw_count = con.execute("""
            SELECT COUNT(*)
            FROM raw.customers
        """).fetchone()[0]

        analytics_count = con.execute("""
            SELECT COUNT(*)
            FROM analytics.customers
        """).fetchone()[0]

        # Verify that no records were lost
        if raw_count != analytics_count:
            raise ValueError("Record count mismatch after transformation.")

        # Inspect the analytical table
        schema = con.execute("""
            DESCRIBE analytics.customers
        """).df()

        # Verify geographic category standardization
        geography = con.execute("""
            SELECT
                geography,
                COUNT(*) AS customers
            FROM analytics.customers
            GROUP BY geography
            ORDER BY customers DESC
        """).df()

    print(f"Raw records: {raw_count:,}")
    print(f"Transformed records: {analytics_count:,}")

    print("\nAnalytical table schema:")
    print(schema[["column_name", "column_type"]])

    print("\nGeographic distribution:")
    print(geography)

    print("\nData transformation completed successfully.")


if __name__ == "__main__":
    transform_customers()