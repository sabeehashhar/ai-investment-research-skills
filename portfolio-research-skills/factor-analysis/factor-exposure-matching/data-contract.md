# Data Contract: factor-exposure-matching

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `target_tickers` | `list[str]` | Yes | — | Tickers of the target (model) portfolio |
| `target_weights` | `list[float]` | No | Equal-weight | Weights of the target portfolio, summing to 1.0 |
| `candidate_tickers` | `list[str]` | Yes | — | Universe of candidate instruments to build the matched portfolio from |
| `start_date` | `str` | Yes | — | Analysis start date (`YYYY-MM-DD`) |
| `end_date` | `str` | No | Today | Analysis end date (`YYYY-MM-DD`) |
| `max_candidates_in_solution` | `int` | No | `10` | Maximum number of candidates with non-zero weight in the solution |

### Validation Rules
- `target_weights` length must equal `target_tickers` length.
- `target_weights` must sum to 1.0 (±0.001 tolerance).
- `candidate_tickers` must contain at least 3 tickers with sufficient history.
- `max_candidates_in_solution` must be ≥ 1 and ≤ `len(candidate_tickers)`.

---

## Outputs

| Field | Type | Description |
|-------|------|-------------|
| `matched_weights` | `dict` | Map of `ticker → weight` for the matched portfolio (only non-zero weights included) |
| `target_factor_loadings` | `dict` | FF factor loadings for the target portfolio: `{factor → beta}` |
| `matched_factor_loadings` | `dict` | FF factor loadings for the matched portfolio: `{factor → beta}` |
| `factor_loading_differences` | `dict` | Absolute difference per factor: `{factor → abs_diff}` |
| `tracking_error_annualised` | `float` | Annualised standard deviation of (matched return − target return) |
| `r_squared_vs_target` | `float` | R² of matched portfolio returns regressed on target portfolio returns |
| `n_candidates_used` | `int` | Number of candidates with non-zero weight in the solution |
| `optimiser_converged` | `bool` | Whether the SLSQP optimiser converged successfully |
| `observations` | `int` | Number of monthly observations used |
| `errors` | `list[str]` | Non-fatal warnings or errors |

### Factors reported
`"Mkt-RF"`, `"SMB"`, `"HML"` (3-factor model used for matching)

### Example output skeleton
```json
{
  "matched_weights": {
    "SPY":  0.45,
    "IWM":  0.20,
    "VTV":  0.35
  },
  "target_factor_loadings": {
    "Mkt-RF": 1.08,
    "SMB": -0.15,
    "HML": 0.22
  },
  "matched_factor_loadings": {
    "Mkt-RF": 1.06,
    "SMB": -0.13,
    "HML": 0.20
  },
  "factor_loading_differences": {
    "Mkt-RF": 0.02,
    "SMB": 0.02,
    "HML": 0.02
  },
  "tracking_error_annualised": 0.032,
  "r_squared_vs_target": 0.961,
  "n_candidates_used": 3,
  "optimiser_converged": true,
  "observations": 60,
  "errors": []
}
```
