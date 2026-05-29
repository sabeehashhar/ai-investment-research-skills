# Data Contract: black-litterman-model

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| tickers | list[str] | yes | — | Asset tickers, e.g. ["AAPL", "MSFT", "JPM", "JNJ"] |
| start_date | str (YYYY-MM-DD) | yes | — | Start of covariance estimation window |
| end_date | str (YYYY-MM-DD) | yes | — | End of covariance estimation window |
| market_weights | dict str→float | no | equal weights | Market-cap portfolio weights. Must sum to 1.0 |
| views | dict str→float | no | {} | Investor views: expected annual return per ticker. Keys are tickers. |
| view_confidence | dict str→float | no | 0.5 per view | Confidence in each view (0=no confidence, 1=full certainty) |
| tau | float | no | 0.05 | Scalar uncertainty of the equilibrium prior |
| risk_free_rate | float | no | 0.045 | Annualised risk-free rate |

### View Sources
Views can be populated by:
- **User-supplied**: provided directly as `views` dict
- **Provider-sourced fair value implied**: agent fetches analyst fair value estimate and current price from the configured equity data provider, computes `implied_return = FV/P - 1`, tagged as `source: "provider_fair_value"`. See `_providers-internal/<provider>/black-litterman-model.md` for field mappings.
- **Morningstar views override user views** only when no user view exists for that ticker

### Constraints
- `len(tickers) >= 2`
- All `market_weights` values >= 0 and sum to 1.0 (within 1e-6)
- `view_confidence` values in [0, 1]
- `tau` in (0, 1); typical range 0.01–0.10

---

## Outputs

### Top-level JSON structure

```json
{
  "asset_names": ["AAPL", "MSFT", "JPM", "JNJ"],
  "equilibrium_returns": {
    "AAPL": 0.1250,
    "MSFT": 0.1180,
    "JPM": 0.0920,
    "JNJ": 0.0680
  },
  "posterior_returns": {
    "AAPL": 0.1520,
    "MSFT": 0.1320,
    "JPM": 0.0890,
    "JNJ": 0.0650
  },
  "views_used": {
    "AAPL": {"view_return": 0.18, "confidence": 0.65, "source": "morningstar_fair_value"},
    "MSFT": {"view_return": 0.14, "confidence": 0.80, "source": "user_supplied"}
  },
  "posterior_covariance": {
    "AAPL": {"AAPL": 0.0784, "MSFT": 0.0512, "JPM": 0.0380, "JNJ": 0.0290},
    "MSFT": {"AAPL": 0.0512, "MSFT": 0.0625, "JPM": 0.0360, "JNJ": 0.0270},
    "JPM":  {"AAPL": 0.0380, "MSFT": 0.0360, "JPM": 0.0841, "JNJ": 0.0310},
    "JNJ":  {"AAPL": 0.0290, "MSFT": 0.0270, "JPM": 0.0310, "JNJ": 0.0529}
  },
  "bl_optimal_weights": {
    "AAPL": 0.3500,
    "MSFT": 0.3000,
    "JPM":  0.2000,
    "JNJ":  0.1500
  },
  "market_weights_used": {
    "AAPL": 0.30,
    "MSFT": 0.30,
    "JPM":  0.20,
    "JNJ":  0.20
  },
  "weight_changes_from_market": {
    "AAPL": 0.0500,
    "MSFT": 0.0000,
    "JPM": 0.0000,
    "JNJ": -0.0500
  },
  "morningstar_views_used": ["AAPL"],
  "metadata": {
    "start_date": "2020-01-01",
    "end_date": "2024-12-31",
    "tau": 0.05,
    "risk_free_rate": 0.045,
    "num_views": 2,
    "lambda_risk_aversion": 2.5
  }
}
```

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| equilibrium_returns | dict str→float | CAPM-implied equilibrium expected returns: π = λΣw_mkt |
| posterior_returns | dict str→float | BL posterior expected returns after incorporating views |
| views_used | dict str→object | Views that were incorporated, with source and confidence |
| posterior_covariance | dict of dicts | Full posterior covariance matrix (n×n) |
| bl_optimal_weights | dict str→float | Mean-variance optimal weights under BL posterior |
| market_weights_used | dict str→float | Market weights used as the equilibrium reference |
| weight_changes_from_market | dict str→float | bl_optimal_weights − market_weights_used |
| morningstar_views_used | list[str] | Tickers where Morningstar FV was the view source |
| metadata.lambda_risk_aversion | float | Risk aversion coefficient λ used for equilibrium |

---

## Notes
- BL optimal weights are computed by mean-variance optimisation under the posterior distribution
  (long-only, fully invested).
- If no views are provided, posterior_returns = equilibrium_returns (the prior is unchanged).
- `posterior_covariance` includes both estimation uncertainty and view uncertainty components.
- All returns are annualised (252 trading days).
- The `views_used` dict only contains tickers for which at least one view was applied.
  Tickers with no view are anchored to the equilibrium.
