# Data Contract — MAALTS Custom Benchmark Builder

## Overview

This contract defines every data concept required by the `maalts-custom-benchmark-builder` skill. Concept names are abstract and provider-agnostic. Provider-specific mappings are maintained in `providers/`.

---

## Data Concepts

| Concept | Type | Description |
|---|---|---|
| `fund_id` | string | Unique identifier for the fund |
| `category_name` | string | Fund category used to confirm multi-asset / alternatives focus |
| `stated_benchmark` | string | Fund's official benchmark as declared in the prospectus |
| `equity_pct_timeseries` | list[{date, pct}] | Historical equity allocation over time |
| `fixed_income_pct_timeseries` | list[{date, pct}] | Historical fixed income allocation over time |
| `alternatives_pct_timeseries` | list[{date, pct}] | Historical alternatives/real assets allocation over time |
| `cash_pct_timeseries` | list[{date, pct}] | Historical cash allocation over time |
| `equity_pct_3yr_avg` | float | Average equity allocation over the trailing 3 years |
| `equity_pct_5yr_avg` | float | Average equity allocation over the trailing 5 years |
| `equity_pct_10yr_avg` | float | Average equity allocation over the trailing 10 years |
| `fixed_income_pct_3yr_avg` | float | Average fixed income allocation over the trailing 3 years |
| `fixed_income_pct_5yr_avg` | float | Average fixed income allocation over the trailing 5 years |
| `fixed_income_pct_10yr_avg` | float | Average fixed income allocation over the trailing 10 years |
| `alternatives_pct_3yr_avg` | float | Average alternatives allocation over the trailing 3 years |
| `cash_pct_3yr_avg` | float | Average cash allocation over the trailing 3 years |
| `etf_proxy_returns` | list[{proxy_name, ticker, return_1yr, return_3yr, return_5yr}] | Returns for each ETF proxy used in the custom benchmark |
| `blended_benchmark_return_1yr` | float | Custom benchmark return for trailing 1 year (calculated) |
| `blended_benchmark_return_3yr` | float | Custom benchmark return for trailing 3 years (calculated) |
| `blended_benchmark_return_5yr` | float | Custom benchmark return for trailing 5 years (calculated) |
| `stated_benchmark_return_1yr` | float | Stated benchmark trailing 1-year return |
| `stated_benchmark_return_3yr` | float | Stated benchmark trailing 3-year annualized return |
| `stated_benchmark_return_5yr` | float | Stated benchmark trailing 5-year annualized return |
| `fund_return_1yr` | float | Fund trailing 1-year total return |
| `fund_return_3yr` | float | Fund trailing 3-year annualized total return |
| `fund_return_5yr` | float | Fund trailing 5-year annualized total return |
| `benchmark_mismatch_flag` | boolean | True if alpha vs. stated benchmark and alpha vs. custom benchmark diverge by more than 200bps |
