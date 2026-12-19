# Causal Decision Science Platform (CDSP)



An end-to-end data science project integrating data engineering,

SQL business analytics, experimentation, causal inference,

machine learning, and business decision optimization.



## First Application: Marketing Incrementality and Customer Targeting



### Business Question



How should an e-commerce company allocate its marketing resources

to maximize incremental profit?



This project uses data from a randomized email marketing experiment

involving 64,000 retail customers to evaluate campaign effectiveness

and translate causal estimates into business recommendations.



## Key Findings



| Metric | Men's Email | Women's Email |
|---|---:|---:|
| Incremental revenue per customer | $0.770 | $0.424 |
| Relative revenue lift | 117.9% | 65.0% |
| Incremental conversion rate | 0.681 pp | 0.311 pp |
| Incremental website visit rate | 7.659 pp | 4.523 pp |
| Holm-adjusted revenue p-value | 2.31e-7 | 0.001128 |



Both campaigns generate statistically significant incremental revenue

relative to the control group under the retrospective analysis plan.



The men's email campaign produces the larger estimated average

revenue effect.



Under an illustrative scenario with a 40% contribution margin and

a campaign cost of $0.10 per customer, estimated incremental profits

are approximately $4,430 and $1,492 for the men's and women's

campaigns, respectively.



Customer segmentation also suggests potential treatment effect

heterogeneity, motivating further investigation of personalized

marketing strategies.



## Analytical Workflow



Raw Customer Data

鈫?Python and SQL ETL

鈫?Automated Data Validation

鈫?Business Analytics

鈫?Experiment Integrity Diagnostics

鈫?Causal Effect Estimation

鈫?Profitability Analysis

鈫?Business Recommendations



## Implemented Capabilities



### Data Engineering



\- Automated ingestion of 64,000 customer records

\- Persistent DuckDB analytical database

\- Raw and analytical data layers

\- SQL-based transformations and standardization

\- 13 automated data quality and reconciliation checks

\- Reproducible end-to-end ETL pipeline



### SQL Business Analytics



\- Business KPIs and campaign performance

\- Conversion funnel analysis

\- Customer segmentation

\- Revenue contribution analysis

\- CTEs, conditional aggregation, and window functions



### Experimentation and Causal Inference



\- Sample ratio mismatch (SRM) testing

\- Covariate balance diagnostics

\- Average treatment effect estimation

\- Heteroskedasticity-robust statistical inference

\- Confidence intervals and relative lift

\- Holm multiple testing adjustment

\- Statistical power and minimum detectable effect analysis

\- Fully interacted regression adjustment

\- Variance reduction assessment



### Business Decision Analysis



\- Incremental revenue estimation

\- Break-even campaign costs

\- Incremental profitability estimation

\- Sensitivity analysis across 18 financial scenarios



## Technical Stack



Python | SQL | DuckDB | Pandas | NumPy | SciPy | Statsmodels | Git



## Analytical Results



Selected reproducible reports:



\- \[Campaign Performance](reports/campaign\_kpis.csv)

\- \[Conversion Funnel](reports/conversion\_funnel.csv)

\- \[Customer Segmentation](reports/customer\_segmentation.csv)

\- \[Experiment Integrity](reports/srm\_test.csv)

\- \[Covariate Balance](reports/covariate\_balance.csv)

\- \[Treatment Effect Estimates](reports/treatment\_effects.csv)

\- \[Power and Sample Size Analysis](reports/power\_mde.csv)

\- \[Covariate-Adjusted Estimates](reports/covariate\_adjusted\_effects.csv)

\- \[Campaign Profitability](reports/campaign\_profitability.csv)



## Reproducing the Analysis



The project was developed using Python 3.12 on Windows.



### 1. Set up the environment



From the project root, run in PowerShell:



```powershell

python -m venv .venv

.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt

```



### 2. Acquire the dataset



Download the Hillstrom MineThatData Email Marketing Experiment:



https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html



Create the local data directories:



```powershell

New-Item -ItemType Directory -Force -Path data/raw, data/processed

```



Save the original dataset as:



`data/raw/hillstrom.csv`



The raw dataset and generated database are excluded from version control.



### 3. Execute the analytical workflows



```powershell

.\\.venv\\Scripts\\python.exe src/cdsp/pipeline.py

.\\.venv\\Scripts\\python.exe src/cdsp/business\_analytics.py

.\\.venv\\Scripts\\python.exe src/cdsp/experimentation.py

```



The workflows generate a validated analytical database and 12 CSV reports.



## Documentation



\- \[Data Dictionary and Quality Assessment](docs/data\_dictionary.md)

\- \[Experiment Analysis Plan](docs/experiment\_plan.md)



## Limitations



\- Campaign costs and contribution margins are not observed.

&#x20; Profitability estimates are conditional on illustrative assumptions.

\- Outcomes cover a two-week follow-up period.

\- The analysis plan is retrospective rather than preregistered.

\- Customer segment differences require further statistical investigation.

\- Automated data validation is implemented, but comprehensive software

&#x20; unit testing remains under development.



## Development Roadmap



\- \[x] Data engineering and validation

\- \[x] SQL business analytics

\- \[x] Experimentation and incrementality measurement

\- \[ ] Predictive machine learning

\- \[ ] Heterogeneous treatment effect estimation and uplift modeling

\- \[ ] Profit-based customer targeting and policy evaluation



## Author



Liqiang Liu, Ph.D. in Economics



Research interests: Applied Microeconomics, Causal Inference, Data Science, and Decision Science.



