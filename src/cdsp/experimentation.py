from business_analytics import export_reports
import numpy as np
import pandas as pd
from pathlib import Path

import duckdb
from scipy.stats import chisquare, norm
from statsmodels.stats.multitest import multipletests
import statsmodels.api as sm

def check_srm(alpha=0.01):

    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"

    with duckdb.connect(str(db_path), read_only=True) as con:

        counts = con.execute("""
            SELECT
                treatment_group,
                COUNT(*) AS observed_count
            FROM analytics.customers
            GROUP BY treatment_group
            ORDER BY treatment_group
        """).df()

    expected_proportions = {
        "Mens E-Mail": 1 / 3,
        "No E-Mail": 1 / 3,
        "Womens E-Mail": 1 / 3
    }

    total_customers = counts["observed_count"].sum()

    counts["expected_proportion"] = (
        counts["treatment_group"].map(expected_proportions)
    )

    counts["observed_proportion"] = (
        counts["observed_count"] / total_customers
    )

    counts["expected_count"] = (
        counts["expected_proportion"] * total_customers
    )

    test_result = chisquare(
        f_obs=counts["observed_count"],
        f_exp=counts["expected_count"]
    )

    chi2_statistic = test_result.statistic
    p_value = test_result.pvalue

    srm_detected = p_value < alpha

    print("\nExperimental Group Allocation:")
    print(counts.to_string(index=False))

    print("\nSample Ratio Mismatch Test:")
    print(f"Chi-squared statistic: {chi2_statistic:.4f}")
    print(f"P-value: {p_value:.4f}")
    print(f"Significance level: {alpha}")
    print(f"SRM detected: {srm_detected}")

    return counts, chi2_statistic, p_value, srm_detected


def check_covariate_balance(threshold=0.1):

    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"

    with duckdb.connect(str(db_path), read_only=True) as con:

        df = con.execute("""
            SELECT
                treatment_group,
                recency_months,
                historical_spend,
                purchased_mens,
                purchased_womens,
                is_new_customer,
                geography,
                purchase_channel
            FROM analytics.customers
        """).df()

    # Convert categorical variables into binary indicators
    df = pd.get_dummies(
        df,
        columns=["geography", "purchase_channel"],
        dtype=float
    )

    covariates = [
        col for col in df.columns
        if col != "treatment_group"
    ]

    control = df.loc[
        df["treatment_group"] == "No E-Mail",
        covariates
    ].astype(float)

    results = []

    for treatment_group in ["Mens E-Mail", "Womens E-Mail"]:

        treatment = df.loc[
            df["treatment_group"] == treatment_group,
            covariates
        ].astype(float)

        treatment_mean = treatment.mean()
        control_mean = control.mean()

        pooled_sd = np.sqrt(
            (treatment.var(ddof=1) + control.var(ddof=1)) / 2
        )

        difference = treatment_mean - control_mean

        smd = difference / pooled_sd
        smd = smd.mask(
            (pooled_sd == 0) & (difference == 0),
            0
        )

        comparison = pd.DataFrame({
            "covariate": covariates,
            "treatment_group": treatment_group,
            "treatment_mean": treatment_mean.values,
            "control_mean": control_mean.values,
            "smd": smd.values
        })

        comparison["abs_smd"] = comparison["smd"].abs()

        comparison["imbalance_flag"] = (
            comparison["abs_smd"] >= threshold
        )

        results.append(comparison)

    balance = pd.concat(results, ignore_index=True)

    balance = balance.sort_values(
        "abs_smd", ascending=False
    )

    print("\nCovariate Balance Diagnostics:")
    print(balance.round(4).to_string(index=False))

    print("\nBalance Summary:")
    print(f"Maximum absolute SMD: {balance['abs_smd'].max():.4f}")
    print(f"Flagged comparisons: {balance['imbalance_flag'].sum()}")
    print(f"Total comparisons: {len(balance)}")

    return balance


def estimate_treatment_effects(alpha=0.05):

    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"

    with duckdb.connect(str(db_path), read_only=True) as con:

        df = con.execute("""
            SELECT
                treatment_group,
                post_campaign_spend,
                converted,
                visited
            FROM analytics.customers
        """).df()

    outcomes = {
        "post_campaign_spend": "revenue_per_customer",
        "converted": "conversion_rate",
        "visited": "visit_rate"
    }

    comparisons = [
        ("Mens E-Mail", "No E-Mail"),
        ("Womens E-Mail", "No E-Mail"),
        ("Mens E-Mail", "Womens E-Mail")
    ]

    results = []

    critical_value = norm.ppf(1 - alpha / 2)

    for treatment_group, reference_group in comparisons:

        for outcome, metric_name in outcomes.items():

            y_treatment = df.loc[
                df["treatment_group"] == treatment_group,
                outcome
            ].astype(float)

            y_reference = df.loc[
                df["treatment_group"] == reference_group,
                outcome
            ].astype(float)

            n_treatment = len(y_treatment)
            n_reference = len(y_reference)

            treatment_mean = y_treatment.mean()
            reference_mean = y_reference.mean()

            # Difference-in-means estimate
            ate = treatment_mean - reference_mean

            # Heteroskedasticity-robust standard error
            se = np.sqrt(
                y_treatment.var(ddof=1) / n_treatment
                + y_reference.var(ddof=1) / n_reference
            )

            # Statistical inference
            z_statistic = ate / se

            p_value = 2 * norm.sf(abs(z_statistic))

            ci_lower = ate - critical_value * se
            ci_upper = ate + critical_value * se

            # Relative lift
            relative_lift = (
                ate / reference_mean
                if reference_mean != 0
                else np.nan
            )

            results.append({
                "metric": metric_name,
                "treatment_group": treatment_group,
                "reference_group": reference_group,
                "n_treatment": n_treatment,
                "n_reference": n_reference,
                "treatment_mean": treatment_mean,
                "reference_mean": reference_mean,
                "ate": ate,
                "standard_error": se,
                "z_statistic": z_statistic,
                "p_value": p_value,
                "ci_lower": ci_lower,
                "ci_upper": ci_upper,
                "relative_lift": relative_lift,
                "significant": p_value < alpha
            })

    effects = pd.DataFrame(results)

    print("\nTreatment Effect Estimates:")

    display_columns = [
        "metric",
        "treatment_group",
        "reference_group",
        "ate",
        "standard_error",
        "ci_lower",
        "ci_upper",
        "p_value",
        "relative_lift",
        "significant"
    ]

    print(
        effects[display_columns]
        .round(6)
        .to_string(index=False)
    )

    return effects


def adjust_multiple_testing(effects, alpha=0.05):

    adjusted = effects.copy()

    # Identify the primary hypothesis family
    primary_mask = (
        (adjusted["metric"] == "revenue_per_customer")
        & (adjusted["reference_group"] == "No E-Mail")
    )

    adjusted["test_family"] = np.where(
        primary_mask,
        "Primary",
        "Exploratory"
    )

    # Initialize adjusted result columns
    adjusted["p_value_holm"] = np.nan

    adjusted["significant_holm"] = pd.Series(
        pd.NA,
        index=adjusted.index,
        dtype="boolean"
    )

    # Holm adjustment for the primary hypothesis family
    reject, adjusted_pvalues, _, _ = multipletests(
        adjusted.loc[primary_mask, "p_value"],
        alpha=alpha,
        method="holm"
    )

    adjusted.loc[primary_mask, "p_value_holm"] = (
        adjusted_pvalues
    )

    adjusted.loc[primary_mask, "significant_holm"] = (
        reject
    )

    print("\nMultiple Hypothesis Testing Adjustment:")

    columns = [
        "metric",
        "treatment_group",
        "reference_group",
        "p_value",
        "p_value_holm",
        "significant_holm"
    ]

    print(
        adjusted.loc[primary_mask, columns].to_string(
            index=False,
            formatters={
                "p_value": lambda x: f"{x:.6e}",
                "p_value_holm": lambda x: f"{x:.6e}"
            }
        )
    )

    return adjusted


def calculate_mde(
    power=0.80,
    family_alpha=0.05,
    target_effect=0.25
):

    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"

    with duckdb.connect(str(db_path), read_only=True) as con:

        summary = con.execute("""
            SELECT
                treatment_group,
                COUNT(*) AS customers,
                AVG(post_campaign_spend) AS mean_revenue,
                STDDEV_SAMP(post_campaign_spend) AS sd_revenue
            FROM analytics.customers
            GROUP BY treatment_group
        """).df()

    summary = summary.set_index("treatment_group")

    n_control = summary.loc["No E-Mail", "customers"]

    control_mean = summary.loc[
        "No E-Mail", "mean_revenue"
    ]

    control_sd = summary.loc[
        "No E-Mail", "sd_revenue"
    ]

    # Conservative significance threshold
    alpha = family_alpha / 2

    z_alpha = norm.ppf(1 - alpha / 2)
    z_power = norm.ppf(power)

    # Required sample size per arm under equal allocation
    required_n = int(np.ceil(
        2 * control_sd**2
        * (z_alpha + z_power)**2
        / target_effect**2
    ))

    results = []

    for treatment_group in ["Mens E-Mail", "Womens E-Mail"]:

        n_treatment = summary.loc[
            treatment_group, "customers"
        ]

        mde = (
            (z_alpha + z_power)
            * control_sd
            * np.sqrt(
                1 / n_treatment + 1 / n_control
            )
        )

        results.append({
            "treatment_group": treatment_group,
            "n_treatment": n_treatment,
            "n_control": n_control,
            "baseline_mean": control_mean,
            "baseline_sd": control_sd,
            "power": power,
            "alpha": alpha,
            "mde": mde,
            "relative_mde": mde / control_mean,
            "target_effect": target_effect,
            "required_n_per_arm": required_n
        })

    mde_results = pd.DataFrame(results)

    print("\nPower and Minimum Detectable Effect:")
    print(mde_results.round(4).to_string(index=False))

    return mde_results


def estimate_adjusted_effects(effects, alpha=0.05):

    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "data" / "processed" / "cdsp.duckdb"

    with duckdb.connect(str(db_path), read_only=True) as con:

        df = con.execute("""
            SELECT
                treatment_group,
                post_campaign_spend,
                recency_months,
                historical_spend,
                purchased_mens,
                purchased_womens,
                is_new_customer,
                geography,
                purchase_channel
            FROM analytics.customers
        """).df()

    # Construct treatment indicators
    treatment = pd.DataFrame({
        "mens_email": (
            df["treatment_group"] == "Mens E-Mail"
        ).astype(float),

        "womens_email": (
            df["treatment_group"] == "Womens E-Mail"
        ).astype(float)
    })

    # Construct pre-treatment covariates
    covariates = df.drop(
        columns=["treatment_group", "post_campaign_spend"]
    )

    # One-hot encoding
    covariates = pd.get_dummies(
        covariates,
        columns=["geography", "purchase_channel"],
        drop_first=True,
        dtype=float
    ).astype(float)

    # Center covariates
    centered = covariates - covariates.mean()

    # Treatment-covariate interactions
    mens_interactions = centered.mul(
        treatment["mens_email"], axis=0
    ).add_prefix("mens_x_")

    womens_interactions = centered.mul(
        treatment["womens_email"], axis=0
    ).add_prefix("womens_x_")

    # Construct regression design matrix
    X = pd.concat(
        [
            treatment,
            centered,
            mens_interactions,
            womens_interactions
        ],
        axis=1
    )

    X = sm.add_constant(X)

    y = df["post_campaign_spend"].astype(float)

    # Estimate OLS with HC2 robust standard errors
    model = sm.OLS(y, X).fit(cov_type="HC2")

    confidence_intervals = model.conf_int(alpha=alpha)

    # Retrieve unadjusted primary estimates
    unadjusted = effects.loc[
        (effects["metric"] == "revenue_per_customer")
        & (effects["reference_group"] == "No E-Mail")
    ].set_index("treatment_group")

    results = []

    comparisons = {
        "mens_email": "Mens E-Mail",
        "womens_email": "Womens E-Mail"
    }

    for coefficient, treatment_group in comparisons.items():

        unadjusted_ate = unadjusted.loc[
            treatment_group, "ate"
        ]

        unadjusted_se = unadjusted.loc[
            treatment_group, "standard_error"
        ]

        adjusted_ate = model.params[coefficient]
        adjusted_se = model.bse[coefficient]

        variance_reduction = (
            1 - adjusted_se**2 / unadjusted_se**2
        )

        results.append({
            "treatment_group": treatment_group,
            "unadjusted_ate": unadjusted_ate,
            "adjusted_ate": adjusted_ate,
            "unadjusted_se": unadjusted_se,
            "adjusted_se": adjusted_se,
            "ci_lower": confidence_intervals.loc[coefficient, 0],
            "ci_upper": confidence_intervals.loc[coefficient, 1],
            "p_value": model.pvalues[coefficient],
            "variance_reduction": variance_reduction
        })

    adjusted_results = pd.DataFrame(results)

    print("\nCovariate-Adjusted Treatment Effects:")
    print(adjusted_results.round(6).to_string(index=False))

    return adjusted_results


def evaluate_campaign_profitability(
    effects,
    margins=(0.25, 0.40, 0.60),
    campaign_costs=(0.05, 0.10, 0.25)
):

    revenue_effects = effects.loc[
        (effects["metric"] == "revenue_per_customer")
        & (effects["reference_group"] == "No E-Mail")
    ]

    results = []

    for _, row in revenue_effects.iterrows():

        treatment_group = row["treatment_group"]
        ate = row["ate"]
        n_customers = row["n_treatment"]

        for margin in margins:

            for cost in campaign_costs:

                incremental_revenue = (
                    n_customers * ate
                )

                break_even_cost = margin * ate

                profit_per_customer = (
                    margin * ate - cost
                )

                incremental_profit = (
                    n_customers * profit_per_customer
                )

                profit_ci_lower = (
                    margin * row["ci_lower"] - cost
                )

                profit_ci_upper = (
                    margin * row["ci_upper"] - cost
                )

                results.append({
                    "treatment_group": treatment_group,
                    "n_customers": n_customers,
                    "contribution_margin": margin,
                    "campaign_cost": cost,
                    "incremental_revenue_per_customer": ate,
                    "total_incremental_revenue": incremental_revenue,
                    "break_even_cost": break_even_cost,
                    "profit_per_customer": profit_per_customer,
                    "total_incremental_profit": incremental_profit,
                    "profit_ci_lower": profit_ci_lower,
                    "profit_ci_upper": profit_ci_upper,
                    "profitable": profit_per_customer > 0
                })

    profitability = pd.DataFrame(results)

    print("\nCampaign Profitability Analysis:")

    print(
        profitability.round(4).to_string(index=False)
    )

    return profitability


if __name__ == "__main__":

    # Experiment integrity diagnostics
    srm_alpha = 0.01

    srm_counts, chi2_stat, srm_p_value, srm_detected = (
        check_srm(alpha=srm_alpha)
    )

    srm_summary = pd.DataFrame([{
        "chi2_statistic": chi2_stat,
        "degrees_of_freedom": len(srm_counts) - 1,
        "p_value": srm_p_value,
        "alpha": srm_alpha,
        "srm_detected": srm_detected
    }])

    balance = check_covariate_balance()

    # Treatment effect estimation
    effects = estimate_treatment_effects()

    adjusted_effects = adjust_multiple_testing(effects)

    # Experiment design
    mde_results = calculate_mde()

    # Regression adjustment
    regression_results = estimate_adjusted_effects(effects)

    # Business decision analysis
    profitability = evaluate_campaign_profitability(effects)

    # Export analytical reports
    reports = {
        "srm_allocation.csv": srm_counts,
        "srm_test.csv": srm_summary,
        "covariate_balance.csv": balance,
        "treatment_effects.csv": adjusted_effects,
        "power_mde.csv": mde_results,
        "covariate_adjusted_effects.csv": regression_results,
        "campaign_profitability.csv": profitability
    }

    print("\nExporting Experimentation Reports:")
    export_reports(reports)