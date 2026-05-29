# Data Contract: portfolio-optimizer

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| tickers | list[str] | yes | — | Asset tickers, e.g. ["SPY", "AGG", "GLD", "VNQ"] |
| start_date | str (YYYY-MM-DD) | yes | — | Start of price history estimation window |
| end_date | str (YYYY-MM-DD) | yes | — | End of price history estimation window |
| objective | str | yes | — | One of: `max_sharpe`, `min_variance`, `max_return`, `risk_parity` |
| target_return | float | no | null | Target minimum annual return (used with `min_variance` or `max_sharpe` as a floor constraint) |
| target_volatility | float | no | null | Target maximum annual volatility (used with `max_return` as a ceiling constraint) |
| min_weight | float | no | 0.0 | Minimum allocation per asset |
| max_weight | float | no | 1.0 | Maximum allocation per asset |
| risk_free_rate | float | no | 0.045 | Annualised risk-free rate for Sharpe calculation |

### Constraints
- `len(tickers) >= 2`
- `objective` must be one of the four defined values
- `min_weight < max_weight`
- `0 <= min_weight` (for long-only), negative allowed for short-selling
- `max_weight <= 1.0`

---

## Outputs

### Top-level JSON structure

```json
{
  "asset_names": ["SPY", "AGG", "GLD", "VNQ"],
  "annual_returns": {"SPY": 0.1350, "AGG": 0.0280, "GLD": 0.0890, "VNQ": 0.0720},
  "annual_volatilities": {"SPY": 0.1850, "AGG": 0.0620, "GLD": 0.1450, "VNQ": 0.2100},
  "optimal_weights": {"SPY": 0.4500, "AGG": 0.3000, "GLD": 0.1500, "VNQ": 0.1000},
  "expected_return": 0.0982,
  "expected_volatility": 0.1105,
  "sharpe_ratio": 0.4832,
  "optimization_status": "success",
  "objective_value": -0.4832,
  "equal_weight_comparison": {
    "weights": {"SPY": 0.25, "AGG": 0.25, "GLD": 0.25, "VNQ": 0.25},
    "expected_return": 0.0810,
    "expected_volatility": 0.1220,
    "sharpe_ratio": 0.2951
  },
  "risk_contributions": {"SPY": 0.4210, "AGG": 0.1050, "GLD": 0.2830, "VNQ": 0.1910},
  "metadata": {
    "start_date": "2020-01-01",
    "end_date": "2024-12-31",
    "num_trading_days": 1258,
    "objective": "max_sharpe",
    "risk_free_rate": 0.045,
    "target_return": null,
    "target_volatility": null,
    "min_weight": 0.0,
    "max_weight": 1.0
  }
}
```

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| optimal_weights | dict str→float | Optimised allocation per ticker, sum = 1.0 |
| expected_return | float | Annualised portfolio expected return |
| expected_volatility | float | Annualised portfolio standard deviation |
| sharpe_ratio | float | (expected_return − risk_free_rate) / expected_volatility |
| optimization_status | str | "success" or failure message from scipy |
| objective_value | float | Raw value of the optimised objective function (negative for maximisation) |
| equal_weight_comparison | object | Same stats for the naive equal-weight portfolio |
| risk_contributions | dict str→float | Each asset's fractional contribution to total portfolio variance |

### risk_contributions definition
```
RC_i = w_i * (Σ * w)[i] / σ_p^2
```
Values sum to 1.0. For risk_parity objective, all values should be approximately equal (1/n).

---

## Notes
- `expected_return` and `expected_volatility` are annualised (252 trading days).
- Weights are rounded to 6 decimal places; sum may differ from 1.0 by at most 1e-5.
- `objective_value` for `max_sharpe` is the negative Sharpe (minimisation convention).
  For `min_variance`, it is the portfolio variance. For `risk_parity`, it is the sum of squared
  risk contribution differences. For `max_return`, it is the negative expected return.
