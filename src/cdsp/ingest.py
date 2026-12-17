from pathlib import Path

import pandas as pd
import duckdb


def ingest_customers():
    # Define project paths
    project_root = Path(__file__).resolve().parents[2]
    csv_path = project_root / "data" / "raw" / "hillstrom.csv"
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"

    # Extract data from the source
    df = pd.read_csv(csv_path)

    # Generate a unique record identifier
    df.insert(0, "customer_row_id", range(1, len(df) + 1))

    # Load data into DuckDB
    with duckdb.connect(str(db_path)) as con:

        con.register("source_data", df)

        con.execute("""
            CREATE OR REPLACE TABLE raw.customers AS
            SELECT *
            FROM source_data
        """)

        # Verify the number of loaded records
        row_count = con.execute("""
            SELECT COUNT(*)
            FROM raw.customers
        """).fetchone()[0]

    print(f"Source records: {len(df):,}")
    print(f"Loaded records: {row_count:,}")
    print("Data ingestion completed successfully.")


if __name__ == "__main__":
    ingest_customers()