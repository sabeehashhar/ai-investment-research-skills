# Data Contract: portfolio-backtest

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tickers` | `list[str]` | Yes | — | List of ticker symbols, e.g. `["AAPL", "MSFT", "BND"]` |
| `weights` | `list[float]` | Yes | — | Portfolio weights; must sum to 1.0 (±0.001 tolerance). Same length as `tickers`. |
| `start_date` | `str` | Yes | — | Backtest start date in `YYYY-MM-DD` format |
| `end_date` | `str` | Yes | — | Backtest end date in `YYYY-MM-DD` format |
| `rebalance_frequency` | `str` | No | `"monthly"` | Rebalancing cadence: `"monthly"`, `"quarterly"`, or `"annual"` |
| `benchmark` | `str` | No | `"SPY"` | Benchmark ticker for comparison |
| `initial_value` | `float` | No | `10000.0` | Starting portfolio value in USD |

---

## Outputs

```json
{
  "growth_series": {
    "2018-01-31": 10000.00,
    "2018-02-28": 9823.45,
    "...": "..."
  },
  "benchmark_growth_series": {
    "2018-01-31": 10000.00,
    "2018-02-28": 9751.23,
    "...": "..."
  },
  "cagr": 0.1123,
  "sharpe": 0.8741,
  "sortino": 1.2034,
  "max_drawdown": -0.2341,
  "calmar_ratio": 0.4798,
  "benchmark_cagr": 0.0987,
  "benchmark_sharpe": 0.7512,
  "benchmark_max_drawdown": -0.3412,
  "total_return": 0.6732,
  "benchmark_total_return": 0.5891,
  "annualised_volatility": 0.1423,
  "benchmark_annualised_volatility": 0.1687,
  "monthly_returns": [
    {
      "year": 2018,
      "month": 1,
      "portfolio_return": 0.0423,
      "benchmark_return": 0.0512
    }
  ],
  "tickers_used": ["AAPL", "MSFT", "BND"],
  "weights_used": [0.4, 0.4, 0.2],
  "tickers_dropped": [],
  "start_date": "2018-01-01",
  "end_date": "2023-12-31",
  "rebalance_frequency": "monthly",
  "initial_value": 10000.0,
  "final_value": 16732.00,
  "benchmark_final_value": 15891.00
}
```

### Output Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `growth_series` | `dict[str, float]` | Month-end portfolio value series (date → value). Date keys are `YYYY-MM-DD`. |
| `benchmark_growth_series` | `dict[str, float]` | Month-end benchmark value series |
| `cagr` | `float` | Compound Annual Growth Rate for the portfolio (decimal, e.g. 0.11 = 11%) |
| `sharpe` | `float` | Annualised Sharpe ratio (risk-free rate = 0 unless FRED data available) |
| `sortino` | `float` | Annualised Sortino ratio (downside deviation denominator) |
| `max_drawdown` | `float` | Maximum peak-to-trough drawdown (negative decimal, e.g. -0.23 = -23%) |
| `calmar_ratio` | `float` | CAGR divided by absolute max drawdown |
| `benchmark_cagr` | `float` | CAGR for the benchmark |
| `benchmark_sharpe` | `float` | Sharpe ratio for the benchmark |
| `benchmark_max_drawdown` | `float` | Max drawdown for the benchmark |
| `total_return` | `float` | Cumulative total return over the period (decimal) |
| `benchmark_total_return` | `float` | Benchmark cumulative total return |
| `annualised_volatility` | `float` | Annualised standard deviation of monthly returns |
| `benchmark_annualised_volatility` | `float` | Benchmark annualised volatility |
| `monthly_returns` | `list[dict]` | Month-by-month returns for portfolio and benchmark |
| `tickers_used` | `list[str]` | Tickers actually used after dropping any with no data |
| `weights_used` | `list[float]` | Renormalised weights after any drops |
| `tickers_dropped` | `list[str]` | Tickers excluded due to missing price history |
| `start_date` | `str` | Actual start date used (may differ if data begins later) |
| `end_date` | `str` | Actual end date used |
| `rebalance_frequency` | `str` | Rebalancing frequency applied |
| `initial_value` | `float` | Starting value in USD |
| `final_value` | `float` | Final portfolio value in USD |
| `benchmark_final_value` | `float` | Final benchmark value in USD |

---

## Notes
- All return/ratio values are decimals (not percentages). Multiply by 100 for display.
- Sharpe and Sortino are annualised from monthly returns using `sqrt(12)` scaling.
- Max drawdown is computed from the full monthly return series (not calendar years).
- Growth series values are computed assuming full reinvestment of dividends (adjusted close prices from yfinance).
