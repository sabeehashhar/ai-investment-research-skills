# Data Contract — Credit Risk Intelligence

## Overview

This contract defines every data concept required by the `credit-risk-intelligence` skill. Concept names are abstract and provider-agnostic. Provider-specific mappings are maintained in `providers/`.

---

## Data Concepts

| Concept | Type | Description |
|---|---|---|
| `fund_id` | string | Unique identifier for the fund |
| `category_name` | string | Fund category used to define the peer universe |
| `subcategory_classification` | enum | IG / HY / Multisector / Bank Loan (derived from category name and portfolio) |
| `hy_pct` | float | Percentage of portfolio in high yield bonds (BB and below) |
| `ig_pct` | float | Percentage of portfolio in investment grade bonds (BBB and above) |
| `govt_pct` | float | Percentage of portfolio in government bonds |
| `avg_credit_quality` | string | Portfolio average credit quality (letter grade or numeric, e.g., A, BBB) |
| `yield` | float | Portfolio yield to maturity or yield to worst (%) |
| `sector_allocation` | list[{sector_name, pct}] | Current portfolio allocation by credit sector |
| `credit_positioning_timeseries` | list[{date, hy_pct, ig_pct}] | Historical IG/HY allocation over time |
| `category_median_hy_pct` | float | Peer median high yield allocation |
| `category_median_ig_pct` | float | Peer median investment grade allocation |
| `stress_period_returns` | list[{period_label, start_date, end_date, fund_return, category_return}] | Returns during GFC, COVID spread widening, 2022 HY selloff |
| `spread_cycle_commentary` | string | Analyst narrative on manager's spread cycle positioning behavior (qualitative) |
| `default_analysis` | string | Analyst narrative on defaulted holdings, exit timing, and P&L impact (HY only, qualitative) |
| `research_as_of_date` | date | Date of most recent analyst research report |
| `credit_verdict` | enum | Conservative / Market-Like / Aggressive vs. peers (derived) |
