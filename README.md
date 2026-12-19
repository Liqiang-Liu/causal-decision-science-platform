# Causal Decision Science Platform (CDSP)

An end-to-end data science portfolio project integrating data engineering, SQL business analytics, experimentation, causal inference, and business decision analysis.

**Current milestone:** Marketing incrementality and campaign profitability analysis. Predictive machine learning, uplift modeling, and profit-based customer targeting are planned extensions.

## First Application: Marketing Incrementality and Customer Targeting

### Business Question

How should an e-commerce company allocate its marketing resources to maximize incremental profit?

This project uses data from a randomized email marketing experiment involving 64,000 retail customers across three groups (men's email, women's email, and no email) to evaluate campaign effectiveness and translate causal estimates into business recommendations.

## Key Findings

| Metric | Men's Email vs. Control | Women's Email vs. Control |
|---|---:|---:|
| Incremental revenue per customer | $0.770 | $0.424 |
| 95% confidence interval for incremental revenue | [$0.485, $1.055] | [$0.169, $0.680] |
| Relative revenue lift | 117.9% | 65.0% |
| Incremental conversion rate | 0.681 pp | 0.311 pp |
| Incremental website visit rate | 7.659 pp | 4.523 pp |
| Holm-adjusted revenue p-value | 2.31e-7 | 0.001128 |

Both campaigns generate statistically significant incremental revenue relative to the control group under the retrospective analysis plan. The men's email campaign produces the larger estimated average revenue effect.

Under an illustrative scenario with a 40% contribution margin and a campaign cost of $0.10 per customer, estimated incremental profits for the respective treatment groups are approximately $4,430 and $1,492. These are scenario-based estimates, not observed profits.

**Business implication:** Under this cost and margin scenario, the men's email campaign is the stronger candidate for further rollout testing. Its estimated incremental profit per customer is positive with a 95% confidence interval excluding zero, whereas the women's campaign's interval includes zero. Customer segmentation suggests potential treatment effect heterogeneity, motivating further investigation of personalized marketing strategies.

## Analytical Workflow

| Stage | Workflow |
|---|---|
| 1. Data engineering | Raw customer data → Python and SQL ETL → Automated data validation |
| 2. Business analytics | KPI reporting, conversion funnels, and customer segmentation |
| 3. Experimentation | Experiment integrity diagnostics → Causal effect estimation |
| 4. Decision analysis | Profitability analysis → Business recommendations |

## Implemented Capabilities

### Data Engineering

- Automated ingestion of 64,000 customer records
- Persistent DuckDB analytical database with raw and analytical data layers
- SQL-based transformations and standardization
- 13 automated data quality and reconciliation checks
- Reproducible end-to-end ETL pipeline

### SQL Business Analytics

- Business KPIs and campaign performance
- Conversion funnel analysis
- Customer segmentation
- Revenue contribution analysis
- CTEs, conditional aggregation, and window functions

### Experimentation and Causal Inference

- Sample ratio mismatch (SRM) testing and covariate balance diagnostics
- Average treatment effect estimation
- Heteroskedasticity-robust statistical inference
- Confidence intervals and relative lift
- Holm multiple testing adjustment for primary revenue comparisons
- Statistical power and minimum detectable effect analysis
- Fully interacted regression adjustment and variance reduction assessment

### Business Decision Analysis

- Incremental revenue estimation
- Break-even campaign costs
- Incremental profitability estimation
- Sensitivity analysis across 18 financial scenarios

## Technical Stack

Python | SQL | DuckDB | pandas | NumPy | SciPy | statsmodels | Git

## Analytical Results

The workflows generate 12 aggregate CSV reports:

| Category | Reports |
|---|---|
| Business KPIs | [Overall KPIs](reports/overall_kpis.csv), [Campaign Performance](reports/campaign_kpis.csv), [Conversion Funnel](reports/conversion_funnel.csv) |
| Customer Analytics | [Customer Segmentation](reports/customer_segmentation.csv), [Revenue Contribution](reports/revenue_contribution.csv) |
| Experiment Integrity | [Treatment Allocation](reports/srm_allocation.csv), [SRM Test](reports/srm_test.csv), [Covariate Balance](reports/covariate_balance.csv) |
| Causal Inference | [Treatment Effect Estimates](reports/treatment_effects.csv), [Covariate-Adjusted Estimates](reports/covariate_adjusted_effects.csv), [Power and Sample Size Analysis](reports/power_mde.csv) |
| Decision Analysis | [Campaign Profitability](reports/campaign_profitability.csv) |

## Reproducing the Analysis

The project was developed using Python 3.12 on Windows. Clone or download the repository, then run the following commands in PowerShell from the project root.

### 1. Set up the environment

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Acquire the dataset

Download the [Hillstrom MineThatData Email Marketing Experiment](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html).

Create the local data directories:

```powershell
New-Item -ItemType Directory -Force -Path data/raw, data/processed
```

Save the original dataset as `data/raw/hillstrom.csv`.

The raw dataset and generated database are excluded from version control.

### 3. Execute the analytical workflows

```powershell
.\.venv\Scripts\python.exe src/cdsp/pipeline.py
.\.venv\Scripts\python.exe src/cdsp/business_analytics.py
.\.venv\Scripts\python.exe src/cdsp/experimentation.py
```

The workflows generate a validated analytical database and 12 CSV reports.

## Documentation

- [Data Dictionary and Quality Assessment](docs/data_dictionary.md)
- [Experiment Analysis Plan](docs/experiment_plan.md)

## Limitations

- Campaign costs and contribution margins are not observed. Profitability estimates are conditional on illustrative assumptions.
- Outcomes cover a two-week follow-up period.
- The analysis plan is retrospective rather than preregistered.
- Customer segment differences require further statistical investigation.
- Automated data validation is implemented, but comprehensive software unit testing remains under development.
- The workflows have been smoke-tested in the development environment; independent clean-environment reproduction has not yet been verified.

## Development Roadmap

- [x] Data engineering and validation
- [x] SQL business analytics
- [x] Experimentation and incrementality measurement
- [ ] Predictive machine learning
- [ ] Heterogeneous treatment effect estimation and uplift modeling
- [ ] Profit-based customer targeting and policy evaluation

## Author

Liqiang Liu, Ph.D. in Economics

Research interests: Applied Microeconomics, Causal Inference, Data Science, and Decision Science.
