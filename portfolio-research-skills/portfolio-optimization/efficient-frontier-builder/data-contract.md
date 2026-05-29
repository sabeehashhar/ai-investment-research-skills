# Data Contract: efficient-frontier-builder

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| tickers | list[str] | yes | — | List of asset ticker symbols, e.g. ["AAPL", "MSFT", "GOOGL"] |
| start_date | str (YYYY-MM-DD) | yes | — | Start of price history window |
| end_date | str (YYYY-MM-DD) | yes | — | End of price history window |
| num_portfolios | int | no | 5000 | Number of random portfolios to simulate via Monte Carlo |
| min_weight | float | no | 0.0 | Minimum weight per asset. Use negative values for short selling |
| max_weight | float | no | 1.0 | Maximum weight per asset |
| allow_short | bool | no | false | Convenience flag; if true, sets min_weight = -1.0 unless min_weight is explicitly provided |
| risk_free_rate | float | no | 0.045 | Annualised risk-free rate used for Sharpe ratio calculation |

### Constraints
- `len(tickers) >= 2`
- `0.0 <= max_weight <= 1.0` (or relaxed if shorting is allowed)
- `min_weight < max_weight`
- `end_date > start_date`
- `num_portfolios` between 100 and 50000

---

## Outputs

### Top-level JSON structure

```json
{
  "asset_names": ["AAPL", "MSFT", "GOOGL"],
  "annual_returns": {"AAPL": 0.18, "MSFT": 0.22, "GOOGL": 0.15},
  "annual_volatilities": {"AAPL": 0.28, "MSFT": 0.25, "GOOGL": 0.30},
  "correlation_matrix": {"AAPL": {"AAPL": 1.0, "MSFT": 0.75, "GOOGL": 0.70}, ...},
  "simulated_portfolios": [...],
  "efficient_frontier_portfolios": [...],
  "min_variance_portfolio": {...},
  "max_sharpe_portfolio": {...},
  "equal_weight_portfolio": {...},
  "metadata": {...}
}
```

### Portfolio object schema (used in simulated_portfolios, efficient_frontier_portfolios)

```json
{
  "weights": {"AAPL": 0.40, "MSFT": 0.35, "GOOGL": 0.25},
  "expected_return": 0.1950,
  "volatility": 0.2300,
  "sharpe_ratio": 0.6739
}
```

### min_variance_portfolio

```json
{
  "weights": {"AAPL": 0.20, "MSFT": 0.50, "GOOGL": 0.30},
  "expected_return": 0.1820,
  "volatility": 0.2105,
  "sharpe_ratio": 0.6516,
  "optimization_status": "success"
}
```

### max_sharpe_portfolio

```json
{
  "weights": {"AAPL": 0.15, "MSFT": 0.60, "GOOGL": 0.25},
  "expected_return": 0.2050,
  "volatility": 0.2230,
  "sharpe_ratio": 0.7175,
  "optimization_status": "success"
}
```

### equal_weight_portfolio

```json
{
  "weights": {"AAPL": 0.3333, "MSFT": 0.3333, "GOOGL": 0.3334},
  "expected_return": 0.1833,
  "volatility": 0.2410,
  "sharpe_ratio": 0.5737
}
```

### metadata

```json
{
  "start_date": "2020-01-01",
  "end_date": "2024-12-31",
  "num_trading_days": 1258,
  "num_portfolios_simulated": 5000,
  "risk_free_rate": 0.045,
  "min_weight": 0.0,
  "max_weight": 1.0
}
```

---

## Notes
- `expected_return` and `volatility` are annualised (252 trading days).
- `sharpe_ratio` = (expected_return - risk_free_rate) / volatility.
- `weights` values sum to 1.0 (within floating-point tolerance).
- `simulated_portfolios` list may be large (up to num_portfolios entries); consumers should paginate or summarise.
- `efficient_frontier_portfolios` is a filtered subset: ~50–200 portfolios forming the upper-left envelope of the simulated set.
