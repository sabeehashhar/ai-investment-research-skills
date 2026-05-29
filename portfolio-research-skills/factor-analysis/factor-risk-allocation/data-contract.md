# Data Contract: factor-risk-allocation

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tickers` | `list[str]` | Yes | — | List of equity ticker symbols |
| `weights` | `list[float]` | No | Equal-weight | Portfolio weights, must sum to 1.0 |
| `start_date` | `str` | Yes | — | Analysis start date (`YYYY-MM-DD`) |
| `end_date` | `str` | No | Today | Analysis end date (`YYYY-MM-DD`) |

### Validation Rules
- `weights` length must equal `tickers` length.
- `weights` must sum to 1.0 (±0.001 tolerance).
- Minimum recommended history: 36 months.

---

## Outputs

| Field | Type | Description |
|-------|------|-------------|
| `factor_variance_contributions` | `dict` | Map of factor name → `{variance_contribution: float, pct_of_total: float}` |
| `systematic_variance_pct` | `float` | Percentage of total portfolio variance explained by all 5 factors combined (0–100) |
| `idiosyncratic_variance_pct` | `float` | Percentage of total portfolio variance attributable to residual/idiosyncratic risk (0–100) |
| `total_portfolio_variance` | `float` | Annualised total portfolio variance |
| `total_portfolio_volatility` | `float` | Annualised portfolio volatility (square root of variance) |
| `r_squared_5factor` | `float` | R² from the FF 5-factor OLS regression (0–1) |
| `factor_betas` | `dict` | Map of factor name → beta coefficient from OLS regression |
| `observations` | `int` | Number of monthly observations used |
| `errors` | `list[str]` | Non-fatal warnings or errors |

### factor_variance_contributions keys
`"Mkt-RF"`, `"SMB"`, `"HML"`, `"RMW"`, `"CMA"`, `"Residual"`

### Example output skeleton
```json
{
  "factor_variance_contributions": {
    "Mkt-RF":    {"variance_contribution": 0.0182, "pct_of_total": 61.2},
    "SMB":       {"variance_contribution": 0.0021, "pct_of_total": 7.1},
    "HML":       {"variance_contribution": 0.0008, "pct_of_total": 2.7},
    "RMW":       {"variance_contribution": 0.0005, "pct_of_total": 1.7},
    "CMA":       {"variance_contribution": 0.0003, "pct_of_total": 1.0},
    "Residual":  {"variance_contribution": 0.0078, "pct_of_total": 26.3}
  },
  "systematic_variance_pct": 73.7,
  "idiosyncratic_variance_pct": 26.3,
  "total_portfolio_variance": 0.0297,
  "total_portfolio_volatility": 0.1723,
  "r_squared_5factor": 0.737,
  "factor_betas": {
    "Mkt-RF": 1.05,
    "SMB": -0.18,
    "HML": 0.09,
    "RMW": 0.14,
    "CMA": -0.06
  },
  "observations": 60,
  "errors": []
}
```

### Notes
- `variance_contribution` values sum to `total_portfolio_variance`.
- `pct_of_total` values sum to 100.
- Per-factor variance contributions use the full covariance decomposition (not just `β_i² · Var(F_i)`), so cross-factor covariance terms are distributed proportionally.
