# Data Contract — EM Debt Intelligence

## Overview

This contract defines every data concept required by the `em-debt-intelligence` skill. Concept names are abstract and provider-agnostic. Provider-specific mappings are maintained in `providers/`.

---

## Data Concepts

| Concept | Type | Description |
|---|---|---|
| `fund_id` | string | Unique identifier for the fund |
| `category_name` | string | Fund category used to confirm EM fixed income focus |
| `country_allocation` | list[{country_name, pct}] | Current top-10 country allocations by percentage |
| `country_allocation_historical` | list[{date, country_name, pct}] | Country allocations at a prior point (3 years ago) for rotation analysis |
| `country_concentration_flag` | boolean | True if any single country exceeds 20% of portfolio |
| `currency_local_pct` | float | Percentage of portfolio in local currency EM bonds |
| `currency_hard_pct` | float | Percentage of portfolio in hard currency (USD/EUR-denominated) EM bonds |
| `usd_denominated_pct` | float | Percentage of portfolio in USD-denominated bonds specifically |
| `yield` | float | Portfolio yield to maturity or yield to worst (%) |
| `avg_credit_quality` | string | Portfolio average credit quality (letter grade) |
| `trailing_return_1yr` | float | Fund trailing 1-year total return (%) |
| `trailing_return_3yr` | float | Fund trailing 3-year annualized total return (%) |
| `trailing_return_5yr` | float | Fund trailing 5-year annualized total return (%) |
| `category_percentile_rank_1yr` | int | Category percentile rank for 1-year return |
| `category_percentile_rank_3yr` | int | Category percentile rank for 3-year return |
| `em_stress_period_returns` | list[{period_label, start_date, end_date, fund_return, category_return}] | Returns during 2013 taper tantrum, 2018 EM selloff, 2022 DM rate shock |
| `top3_country_rationale` | string | Analyst narrative on rationale for top-3 country overweights (qualitative) |
| `geopolitical_risk_commentary` | string | Analyst flags on politically unstable or sanctions-exposed country exposure (qualitative) |
| `data_as_of_date` | date | Date of the most recent portfolio data snapshot |
| `data_staleness_flag` | boolean | True if portfolio data is more than 3 months old |
