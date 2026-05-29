# Data Contract — Fixed Income Duration Intelligence

## Overview

This contract defines every data concept required by the `fixed-income-duration-intelligence` skill. Concept names are abstract and provider-agnostic. Provider-specific mappings are maintained in `providers/`.

---

## Data Concepts

| Concept | Type | Description |
|---|---|---|
| `fund_id` | string | Unique identifier for the fund (resolved from ticker or name) |
| `category_name` | string | Peer category used to define the fund's comparison universe |
| `manager_start_date` | date | Date the current manager(s) began managing the fund; used as time anchor |
| `fund_duration` | float | Current effective duration of the fund in years |
| `category_median_duration` | float | Median effective duration across category peers at the current date |
| `duration_timeseries` | list[{date, duration}] | Historical effective duration values over time; used to assess drift |
| `duration_stance_verdict` | enum | Short / In-Line / Long vs. category median (derived, not fetched) |
| `trailing_return_1yr` | float | Fund trailing 1-year total return (%) |
| `trailing_return_3yr` | float | Fund trailing 3-year annualized total return (%) |
| `trailing_return_5yr` | float | Fund trailing 5-year annualized total return (%) |
| `category_return_1yr` | float | Category median 1-year return for peer comparison |
| `category_return_3yr` | float | Category median 3-year return for peer comparison |
| `category_return_5yr` | float | Category median 5-year return for peer comparison |
| `percentile_rank_1yr` | int | Fund's percentile rank within category for 1-year return (1 = best) |
| `percentile_rank_3yr` | int | Fund's percentile rank within category for 3-year return |
| `percentile_rank_5yr` | int | Fund's percentile rank within category for 5-year return |
| `stress_period_returns` | list[{period_label, start_date, end_date, fund_return, category_return}] | Returns during 2022 rate shock, 2020 flight-to-quality, 2013 taper tantrum |
| `duration_drift_flag` | boolean | True if duration changed by more than 1 year at any point in the time series |
| `duration_verdict` | string | Free-text one-sentence summary of the duration stance and its performance impact |
