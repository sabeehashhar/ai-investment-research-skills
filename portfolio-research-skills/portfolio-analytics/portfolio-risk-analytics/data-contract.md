# Data Contract: portfolio-risk-analytics

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tickers` | `list[str]` | Yes | — | List of ticker symbols |
| `weights` | `list[float]` | Yes | — | Portfolio weights; must sum to 1.0 (±0.001 tolerance) |
| `lookback_period` | `str` | No | `"3y"` | Lookback as a period string: `"1y"`, `"3y"`, `"5y"`, `"10y"`. Alternatively, provide `start_date`. |
| `start_date` | `str` | No | — | Explicit start date in `YYYY-MM-DD` format. If provided, overrides `lookback_period`. |
| `benchmark` | `str` | No | `"SPY"` | Benchmark ticker for comparison |
| `confidence_levels` | `list[float]` | No | `[0.95, 0.99]` | Confidence levels for VaR and CVaR computation |
| `rolling_window` | `int` | No | `12` | Rolling volatility window in months |

---

## Outputs

```json
{
  "annualised_volatility": 0.1423,
  "benchmark_annualised_volatility": 0.1687,
  "var_95": -0.0412,
  "var_99": -0.0734,
  "cvar_95": -0.0589,
  "cvar_99": -0.0891,
  "benchmark_var_95": -0.0487,
  "benchmark_var_99": -0.0812,
  "benchmark_cvar_95": -0.0634,
  "benchmark_cvar_99": -0.0945,
  "max_drawdown": -0.2341,
  "max_drawdown_start": "2022-01-31",
  "max_drawdown_trough": "2022-10-31",
  "max_drawdown_end": "2023-07-31",
  "max_drawdown_duration_days": 546,
  "max_drawdown_recovery_days": 273,
  "benchmark_max_drawdown": -0.3412,
  "beta": 0.8734,
  "correlation_matrix": {
    "AAPL": {"AAPL": 1.0, "MSFT": 0.82, "BND": -0.12},
    "MSFT": {"AAPL": 0.82, "MSFT": 1.0, "BND": -0.09},
    "BND": {"AAPL": -0.12, "MSFT": -0.09, "BND": 1.0}
  },
  "portfolio_benchmark_correlation": 0.9123,
  "rolling_volatility_series": {
    "2019-01-31": 0.1234,
    "2019-02-28": 0.1198,
    "...": "..."
  },
  "benchmark_rolling_volatility_series": {
    "2019-01-31": 0.1456,
    "...": "..."
  },
  "drawdown_series": {
    "2018-01-31": 0.0,
    "2018-02-28": -0.0312,
    "...": "..."
  },
  "risk_free_rate_annual": 0.045,
  "risk_free_rate_source": "FRED DTB3",
  "lookback_period": "3y",
  "start_date": "2021-01-01",
  "end_date": "2023-12-31",
  "n_monthly_observations": 36,
  "tickers_used": ["AAPL", "MSFT", "BND"],
  "weights_used": [0.4, 0.4, 0.2],
  "tickers_dropped": []
}
```

### Output Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `annualised_volatility` | `float` | Portfolio annualised standard deviation of monthly returns × √12 |
| `benchmark_annualised_volatility` | `float` | Same metric for benchmark |
| `var_95` | `float` | Historical 5th percentile monthly return (VaR at 95% confidence); negative decimal |
| `var_99` | `float` | Historical 1st percentile monthly return (VaR at 99% confidence); negative decimal |
| `cvar_95` | `float` | Mean of returns below the 5th percentile (Expected Shortfall at 95%); negative decimal |
| `cvar_99` | `float` | Mean of returns below the 1st percentile (Expected Shortfall at 99%); negative decimal |
| `max_drawdown` | `float` | Maximum peak-to-trough drawdown (negative decimal) |
| `max_drawdown_start` | `str` | Date the drawdown period began (last peak before max drawdown) |
| `max_drawdown_trough` | `str` | Date of the maximum drawdown trough |
| `max_drawdown_end` | `str` | Date portfolio recovered to prior peak (null if not yet recovered) |
| `max_drawdown_duration_days` | `int` | Days from peak to trough |
| `max_drawdown_recovery_days` | `int` | Days from trough to recovery (null if not yet recovered) |
| `beta` | `float` | Portfolio beta relative to benchmark (OLS regression of monthly returns) |
| `correlation_matrix` | `dict[str, dict[str, float]]` | Pairwise Pearson correlation matrix for individual holdings |
| `portfolio_benchmark_correlation` | `float` | Correlation of portfolio returns vs benchmark returns |
| `rolling_volatility_series` | `dict[str, float]` | Rolling 12-month annualised volatility (date → value) |
| `benchmark_rolling_volatility_series` | `dict[str, float]` | Same for benchmark |
| `drawdown_series` | `dict[str, float]` | Month-end drawdown level from peak (date → negative decimal) |
| `risk_free_rate_annual` | `float` | Risk-free rate used (annual decimal) |
| `risk_free_rate_source` | `str` | Source of the risk-free rate (e.g., "FRED DTB3" or "default 0.045") |
| `n_monthly_observations` | `int` | Number of monthly return observations used |

---

## Notes
- VaR and CVaR are computed using the **historical simulation** method (empirical distribution of past returns). No parametric distribution is assumed.
- VaR and CVaR are expressed as monthly figures (not annualised). To approximate annual VaR, multiply by √12 (parametric approximation only).
- Beta is computed via OLS regression: `portfolio_returns ~ benchmark_returns`.
- Rolling volatility uses a 12-month (default) trailing window. Windows with fewer than 6 observations are excluded.
