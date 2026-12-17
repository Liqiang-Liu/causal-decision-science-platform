\# Data Dictionary



\## 1. Dataset Overview



\- Dataset: Hillstrom MineThatData Email Marketing Experiment

\- Source: Kevin Hillstrom, MineThatData (March 2008)

\- Unit of observation: Individual customer, as described by the source

\- Number of observations: 64,000

\- Number of original variables: 12

\- Experimental design: Three-arm randomized experiment

\- Follow-up period: Two weeks

\- Raw data location: data/raw/hillstrom.csv



Source documentation:

https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html



\## 2. Variable Definitions



| Variable | Data Type | Description | Analytical Role |

|---|---|---|---|

| recency | Integer | Months since the customer's last purchase | Covariate |

| history\_segment | String | Historical spending category | Covariate |

| history | Float | Spending during the previous 12 months | Covariate |

| mens | Binary | Prior purchase of men's merchandise | Covariate |

| womens | Binary | Prior purchase of women's merchandise | Covariate |

| zip\_code | String | Geographic classification | Covariate |

| newbie | Binary | Customer acquired within the previous 12 months | Covariate |

| channel | String | Historical purchasing channel | Covariate |

| segment | String | Assigned email marketing intervention | Treatment |

| visit | Binary | Website visit during follow-up | Outcome |

| conversion | Binary | Purchase during follow-up | Outcome |

| spend | Float | Customer spending during follow-up in USD | Outcome |



\## 3. Experimental Groups



| Treatment Assignment | Description | Observations |

|---|---|---:|

| No E-Mail | Control group | 21,306 |

| Mens E-Mail | Men's merchandise email | 21,307 |

| Womens E-Mail | Women's merchandise email | 21,387 |

| Total | | 64,000 |



\## 4. Data Quality Assessment



\- No missing values were detected.

\- All binary variables contain valid values.

\- Numerical variables have plausible observed ranges.

\- Historical spending categories agree with recorded spending.

\- Purchase conversions are consistent with positive spending.

\- All recorded purchasers also visited the website.

\- Preliminary covariate comparisons reveal no substantial imbalance.

\- Formal experiment integrity diagnostics will be conducted

&#x20; separately.



\## 5. Data Cleaning Decisions



\- Preserve the original raw CSV file.

\- Standardize "Surburban" to "Suburban" during transformation.

\- Retain all 64,000 observations.

\- Retain legitimate zero-valued outcomes.

\- Do not remove high-spending observations without justification.

\- Perform all transformations programmatically.



\## 6. Known Data Limitations



\- No unique customer identifier is available.

\- There are 6,562 exact duplicate rows beyond their first

&#x20; occurrences. They are retained because distinct customers

&#x20; may have identical recorded characteristics.

\- Detailed transaction histories are unavailable.

\- Campaign costs and profit margins are unavailable.

\- Outcomes cover only a two-week follow-up period.

\- The dataset originates from 2008, which may limit the

&#x20; generalizability of findings to contemporary businesses.



\## 7. Analytical Considerations



Pre-treatment covariates, treatment assignments, and

post-treatment outcomes must be distinguished throughout

the analytical pipeline.



Post-treatment variables must not be used as baseline

features for pre-campaign customer targeting.



Any profitability analysis must explicitly document

assumptions regarding campaign costs and contribution margins.

