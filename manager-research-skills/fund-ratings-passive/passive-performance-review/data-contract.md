# Data Contract — Passive Performance Review

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| trailing_return_1yr | numeric (%) | Fund net total return over trailing 1 year | Step 2, Step 5 |
| trailing_return_3yr | numeric (%) | Fund net total return over trailing 3 years, annualised | Step 2, Step 5 |
| trailing_return_5yr | numeric (%) | Fund net total return over trailing 5 years, annualised | Step 2, Step 5 |
| trailing_return_10yr | numeric (%) | Fund net total return over trailing 10 years, annualised; use since-inception if shorter | Step 2, Step 5 |
| benchmark_return_matching_periods | numeric (%) | Primary benchmark return for 1yr, 3yr, 5yr, 10yr matching the fund's trailing return periods | Step 2, Step 4, Step 5 |
| category_return_matching_periods | numeric (%) | Category median return for each matching trailing period | Step 2, Step 4, Step 5 |
| percentile_rank_1yr | numeric (integer) | Fund percentile rank within category over 1yr (lower = better) | Step 2, Step 5 |
| percentile_rank_3yr | numeric (integer) | Fund percentile rank within category over 3yr | Step 2, Step 5 |
| percentile_rank_5yr | numeric (integer) | Fund percentile rank within category over 5yr | Step 2, Step 5 |
| sharpe_ratio_3yr | numeric | Risk-adjusted return relative to the risk-free rate over 3 years | Step 2, Step 5 |
| std_dev_3yr | numeric (%) | Annualised standard deviation of monthly returns over 3 years | Step 2, Step 5 |
| up_capture_3yr | numeric (%) | Fund return in up markets as a percentage of benchmark return in up markets, 3yr | Step 2, Step 5 |
| down_capture_3yr | numeric (%) | Fund return in down markets as a percentage of benchmark return in down markets, 3yr | Step 2, Step 5 |
| rolling_3yr_vs_category_pct_above_median | numeric (%) | Percentage of rolling 3yr windows in which the fund exceeded the category median return | Step 3, Step 5 |
| max_drawdown | qualitative | Maximum peak-to-trough decline and the recovery period; from analyst research | Step 2, Step 5 |
| regime_sensitivity_note | qualitative | Description of market environments where strategy has historically outperformed/underperformed; factor funds only | Step 4, Step 5 |
| performance_verdict | categorical | Summary verdict: As Expected / Mild Underperformance / Material Underperformance | Step 5 |
