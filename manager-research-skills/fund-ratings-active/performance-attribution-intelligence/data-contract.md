# Data Contract — Performance Attribution Intelligence

This document defines every data concept required by the Performance Attribution Intelligence skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description |
|---|---|---|
| `trailing_return_1yr` | float (%) | Fund annualized total return, trailing 1 year |
| `trailing_return_3yr` | float (%) | Fund annualized total return, trailing 3 years |
| `trailing_return_5yr` | float (%) | Fund annualized total return, trailing 5 years |
| `trailing_return_10yr` | float (%) | Fund annualized total return, trailing 10 years |
| `trailing_return_full_tenure` | float (%) | Fund annualized total return since current manager start date |
| `benchmark_return_matching_periods` | list of floats (%) | Benchmark returns for each matching trailing and custom period |
| `category_return_matching_periods` | list of floats (%) | Category average returns for each matching trailing period |
| `percentile_rank_1yr` | integer (1–100) | Category percentile rank for 1-year trailing return |
| `percentile_rank_3yr` | integer (1–100) | Category percentile rank for 3-year trailing return |
| `percentile_rank_5yr` | integer (1–100) | Category percentile rank for 5-year trailing return |
| `calendar_year_returns` | list of {year, fund_return, benchmark_return, percentile_rank} | Annual returns and category ranks for each calendar year in tenure |
| `rolling_3yr_excess_returns` | list of {period_end, excess_return} | Rolling 3-year excess returns vs. benchmark for all available windows |
| `pct_periods_outperformed` | float (%) | Percentage of rolling 3-year windows where fund exceeded benchmark |
| `up_capture_3yr` | float (%) | Up-market capture ratio vs. benchmark, 3-year annualized |
| `down_capture_3yr` | float (%) | Down-market capture ratio vs. benchmark, 3-year annualized |
| `tracking_error_3yr` | float (%) | Annualized tracking error vs. benchmark, 3-year |
| `sharpe_ratio_3yr` | float | Sharpe ratio, 3-year annualized |
| `info_ratio_3yr` | float | Information ratio vs. benchmark, 3-year |
| `std_dev_3yr` | float (%) | Annualized standard deviation, 3-year |
| `alpha_3yr` | float (%) | Jensen's alpha vs. benchmark, 3-year |
| `beta_3yr` | float | Beta vs. benchmark, 3-year |
| `attribution_sector_allocation` | float (%) | Contribution to excess return from sector allocation decisions |
| `attribution_stock_selection` | float (%) | Contribution to excess return from individual stock selection |
| `attribution_interaction` | float (%) | Interaction effect in Brinson attribution decomposition |
| `performance_verdict` | enum: Consistent Outperformer / Inconsistent / Underperformer | Final performance verdict |
