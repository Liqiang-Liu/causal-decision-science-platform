from pathlib import Path

import duckdb


def initialize_database():
    # Define project paths
    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"
    sql_path = project_root / "sql" / "01_create_schemas.sql"

    # Read the SQL script
    schema_sql = sql_path.read_text(encoding="utf-8-sig")

    # Connect to the database and create schemas
    with duckdb.connect(str(db_path)) as con:
        con.execute(schema_sql)

        # Verify that the schemas exist
        schemas = con.execute("""
            SELECT schema_name
            FROM information_schema.schemata
            WHERE schema_name IN ('raw', 'analytics')
            ORDER BY schema_name
        """).fetchall()

    print("Database initialized successfully.")
    print(f"Database location: {db_path}")
    print(f"Schemas created: {schemas}")


if __name__ == "__main__":
    initialize_database()