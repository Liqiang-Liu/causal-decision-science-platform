from pathlib import Path

import duckdb


def execute_query(sql_filename):

    project_root = Path(__file__).resolve().parents[2]

    db_path = project_root / "data" / "processed" / "cdsp.duckdb"
    sql_path = project_root / "sql" / sql_filename

    query = sql_path.read_text(encoding="utf-8-sig")

    with duckdb.connect(str(db_path), read_only=True) as con:
        results = con.execute(query).df()

    return results


def calculate_overall_kpis():
    return execute_query("03_overall_kpis.sql")


def calculate_campaign_kpis():
    return execute_query("04_campaign_kpis.sql")


def calculate_conversion_funnel():
    return execute_query("05_conversion_funnel.sql")


def calculate_customer_segmentation():
    return execute_query("06_customer_segmentation.sql")


def calculate_revenue_contribution():
    return execute_query("07_revenue_contribution.sql")


def export_reports(reports):

    project_root = Path(__file__).resolve().parents[2]
    reports_dir = project_root / "reports"

    reports_dir.mkdir(parents=True, exist_ok=True)

    for filename, df in reports.items():

        output_path = reports_dir / filename

        df.to_csv(output_path, index=False)

        print(f"Report exported: {output_path}")


if __name__ == "__main__":

    overall_kpis = calculate_overall_kpis()
    campaign_kpis = calculate_campaign_kpis()
    conversion_funnel = calculate_conversion_funnel()
    customer_segmentation = calculate_customer_segmentation()
    revenue_contribution = calculate_revenue_contribution()

    print("\nOverall Business KPIs:")
    print(overall_kpis.T)

    print("\nCampaign-Level KPIs:")
    print(campaign_kpis.to_string(index=False))

    print("\nConversion Funnel:")
    print(conversion_funnel.to_string(index=False))

    print("\nCustomer Segmentation:")
    print(customer_segmentation.to_string(index=False))

    print("\nRevenue Contribution:")
    print(revenue_contribution.to_string(index=False))

    reports = {
        "overall_kpis.csv": overall_kpis,
        "campaign_kpis.csv": campaign_kpis,
        "conversion_funnel.csv": conversion_funnel,
        "customer_segmentation.csv": customer_segmentation,
        "revenue_contribution.csv": revenue_contribution
    }

    print("\nExporting Business Analytics Reports:")
    export_reports(reports)