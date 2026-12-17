from time import perf_counter

from init_db import initialize_database
from ingest import ingest_customers
from validate_raw import validate_raw_data
from transform import transform_customers
from validate_analytics import validate_analytics_data


def run_pipeline():

    start_time = perf_counter()

    steps = [
        ("Initialize database", initialize_database),
        ("Ingest raw customer data", ingest_customers),
        ("Validate raw data", validate_raw_data),
        ("Transform customer data", transform_customers),
        ("Validate analytical data", validate_analytics_data)
    ]

    for step_number, (step_name, step_function) in enumerate(
        steps, start=1
    ):

        print(f"\n{'=' * 60}")
        print(f"Step {step_number}: {step_name}")
        print("=" * 60)

        step_start = perf_counter()

        step_function()

        elapsed = perf_counter() - step_start

        print(f"Step completed in {elapsed:.2f} seconds.")

    total_elapsed = perf_counter() - start_time

    print(f"\n{'=' * 60}")
    print("ETL pipeline completed successfully.")
    print(f"Total execution time: {total_elapsed:.2f} seconds.")
    print("=" * 60)


if __name__ == "__main__":
    run_pipeline()