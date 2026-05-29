# Data Contract: rolling-optimization

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| tickers | list[str] | yes | — | Asset tickers, e.g. ["SPY", "AGG", "GLD", "VNQ"] |
| start_date | str (YYYY-MM-DD) | yes | — | Start of full history (must include lookback_window before first rebalance) |
| end_date | str (YYYY-MM-DD) | yes | — | End of history |
| rebalance_frequency | str | yes | — | One of: `monthly`, `quarterly` |
| lookback_window | int | no | 252 | Number of trading days used to estimate returns and covariance at each rebalance |
| objective | str | yes | — | One of: `max_sharpe`, `min_variance` |
| min_weight | float | no | 0.0 | Minimum weight per asset |
| max_weight | float | no | 1.0 | Maximum weight per asset |
| risk_free_rate | float | no | 0.045 | Annualised risk-free rate for Sharpe calculation |

### Constraints
- `len(tickers) >= 2`
- `objective` in {"max_sharpe", "min_variance"}
- `rebalance_frequency` in {"monthly", "quarterly"}
- Date range must be sufficient: `end_date - start_date >= lookback_window + 2 rebalance periods`
- `lookback_window >= 30` (minimum for reliable covariance estimation)

---

## Outputs

### Top-level JSON structure

```json
{
  "asset_names": ["SPY", "AGG", "GLD", "VNQ"],
  "weight_history": {
    "2016-01-04": {"SPY": 0.4500, "AGG": 0.2500, "GLD": 0.2000, "VNQ": 0.1000},
    "2016-04-01": {"SPY": 0.4200, "AGG": 0.3000, "GLD": 0.1800, "VNQ": 0.1000},
    "...": {}
  },
  "cumulative_return_series": {
    "2016-01-04": 1.0000,
    "2016-02-01": 0.9820,
    "2016-03-01": 1.0150,
    "...": {}
  },
  "equal_weight_cumulative_return": {
    "2016-01-04": 1.0000,
    "...": {}
  },
  "static_optimal_cumulative_return": {
    "2016-01-04": 1.0000,
    "...": {}
  },
  "turnover_series": {
    "2016-04-01": 0.1250,
    "2016-07-01": 0.0980,
    "...": {}
  },
  "rolling_sharpe": {
    "2017-01-03": 0.8500,
    "2017-04-03": 0.9200,
    "...": {}
  },
  "avg_turnover": 0.1050,
  "final_weights": {
    "SPY": 0.4800,
    "AGG": 0.2200,
    "GLD": 0.1800,
    "VNQ": 0.1200
  },
  "summary_stats": {
    "rolling_optimal": {
      "total_return": 0.8950,
      "annualised_return": 0.0870,
      "annualised_volatility": 0.0980,
      "sharpe_ratio": 0.4286,
      "max_drawdown": -0.1850
    },
    "equal_weight": {
      "total_return": 0.7200,
      "annualised_return": 0.0720,
      "annualised_volatility": 0.1050,
      "sharpe_ratio": 0.2571,
      "max_drawdown": -0.2100
    },
    "static_optimal": {
      "total_return": 0.8620,
      "annualised_return": 0.0840,
      "annualised_volatility": 0.0960,
      "sharpe_ratio": 0.4063,
      "max_drawdown": -0.1920
    }
  },
  "rebalance_dates": ["2016-01-04", "2016-04-01", "..."],
  "metadata": {
    "start_date": "2015-01-01",
    "end_date": "2024-12-31",
    "rebalance_frequency": "quarterly",
    "lookback_window": 252,
    "objective": "max_sharpe",
    "num_rebalances": 36,
    "risk_free_rate": 0.045,
    "min_weight": 0.0,
    "max_weight": 1.0
  }
}
```

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| weight_history | dict date→{ticker→float} | Target weights set at each rebalance date |
| cumulative_return_series | dict date→float | Portfolio value (starting at 1.0) measured daily |
| equal_weight_cumulative_return | dict date→float | Benchmark equal-weight portfolio, same daily cadence |
| static_optimal_cumulative_return | dict date→float | Single-shot optimisation on full history, applied statically |
| turnover_series | dict date→float | One-way turnover at each rebalance (after drift, before rebalance) |
| rolling_sharpe | dict date→float | Trailing 252-day Sharpe ratio, computed at each rebalance |
| avg_turnover | float | Simple average of turnover_series values |
| final_weights | dict str→float | Most recently set target weights |
| summary_stats | object | Performance summary for rolling optimal, equal weight, and static optimal |
| rebalance_dates | list[str] | All dates at which rebalancing occurred |

### summary_stats sub-fields

| Field | Description |
|-------|-------------|
| total_return | Cumulative total return over full period |
| annualised_return | Geometric annualised return |
| annualised_volatility | Annualised standard deviation of daily returns |
| sharpe_ratio | (annualised_return − risk_free_rate) / annualised_volatility |
| max_drawdown | Maximum peak-to-trough drawdown (negative value) |

---

## Notes
- `cumulative_return_series` is computed daily (all trading days), not just rebalance dates.
  Between rebalance dates, the portfolio drifts with market returns before being reset.
- Turnover at date T = 0.5 * Σ|w_target,T − w_drifted,T−| (one-way measure; values in [0, 1]).
- `rolling_sharpe` requires at least 252 days of return history; values before that point are null.
- All returns are total returns (dividends included via adjusted prices from yfinance).
- Dates in all dicts are ISO format strings: "YYYY-MM-DD".
