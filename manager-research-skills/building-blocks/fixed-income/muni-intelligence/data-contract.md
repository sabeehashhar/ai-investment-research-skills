# Data Contract — Muni Intelligence

## Overview

This contract defines every data concept required by the `muni-intelligence` skill. Concept names are abstract and provider-agnostic. Provider-specific mappings are maintained in `providers/`.

---

## Data Concepts

| Concept | Type | Description |
|---|---|---|
| `fund_id` | string | Unique identifier for the fund |
| `category_name` | string | Fund category used to confirm muni focus and sub-type |
| `muni_subtype` | enum | National IG / High Yield Muni / State-Specific / Short-Intermediate (derived) |
| `muni_sector_allocation` | list[{sector_name, pct}] | Current allocation by muni revenue sector (hospital, transportation, education, etc.) |
| `muni_sector_allocation_historical` | list[{date, sector_name, pct}] | Sector allocation at a prior point (3 years ago) for rotation analysis |
| `state_allocation` | list[{state_name, pct}] | Current top-10 state/territory allocations |
| `puerto_rico_exposure` | float | Portfolio percentage in Puerto Rico obligations; 0 if none |
| `territory_exposure` | list[{territory_name, pct}] | Allocation to U.S. territories (Puerto Rico, USVI, Guam, etc.) |
| `credit_quality_distribution` | list[{rating_bucket, pct}] | Distribution across AAA, AA, A, BBB, below-BBB, unrated buckets |
| `avg_credit_quality` | string | Portfolio average credit quality |
| `yield` | float | Portfolio yield to maturity or yield to worst (%) |
| `after_tax_yield_equivalent_37pct` | float | Calculated field: yield / (1 - 0.37); indicative for 37% marginal tax bracket |
| `muni_ratio` | string | Qualitative description of current muni ratio relative to Treasuries (from analyst research or market context) |
| `trailing_return_1yr` | float | Fund trailing 1-year total return (%) |
| `trailing_return_3yr` | float | Fund trailing 3-year annualized total return (%) |
| `trailing_return_5yr` | float | Fund trailing 5-year annualized total return (%) |
| `category_percentile_rank_1yr` | int | Category percentile rank for 1-year return |
| `category_percentile_rank_3yr` | int | Category percentile rank for 3-year return |
| `peer_sector_comparison` | list[{sector_name, fund_pct, category_median_pct}] | Comparison of fund sector weights to category medians |
| `stressed_sector_commentary` | string | Analyst narrative on exposure to stressed sectors (healthcare, higher education, etc.) |
| `deal_selection_commentary` | string | Analyst narrative on primary vs. secondary market participation and deal selection discipline |
| `state_concentration_flag` | boolean | True if any single state exceeds 20% for a national muni fund |
| `sector_concentration_flag` | boolean | True if any single sector exceeds 25% of portfolio |
