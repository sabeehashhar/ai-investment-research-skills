# Data Contract: fama-french-regression

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tickers` | `list[str]` | Yes | — | List of equity ticker symbols (e.g. `["AAPL", "MSFT", "JPM"]`) |
| `weights` | `list[float]` | No | Equal-weight | Portfolio weights, must sum to 1.0. If omitted, equal weights are applied. |
| `start_date` | `str` | Yes | — | Analysis start date in `YYYY-MM-DD` format |
| `end_date` | `str` | No | Today | Analysis end date in `YYYY-MM-DD` format |
| `model` | `str` | No | `"3factor"` | Factor model: `"3factor"`, `"5factor"`, or `"6factor"` |
| `frequency` | `str` | No | `"monthly"` | Return sampling frequency: `"daily"` or `"monthly"` |

### Validation Rules
- `weights` must have the same length as `tickers`.
- `weights` must sum to 1.0 (±0.001 tolerance).
- `start_date` must precede `end_date`.
- Minimum recommended history: 36 months. Fewer than 24 observations triggers a warning.

---

## Outputs

| Field | Type | Description |
|-------|------|-------------|
| `alpha_annualised` | `float` | Annualised Jensen's alpha (decimal). Multiply by 100 for percentage. |
| `alpha_tstat` | `float` | t-statistic for alpha (Newey-West HAC) |
| `alpha_pvalue` | `float` | Two-tailed p-value for alpha |
| `factor_loadings` | `dict` | Map of factor name → `{beta: float, tstat: float, pvalue: float}` |
| `r_squared` | `float` | Regression R² (0–1) |
| `adj_r_squared` | `float` | Adjusted R² |
| `information_ratio` | `float` | Alpha / residual volatility (annualised) |
| `rolling_betas` | `dict` | Map of `"YYYY-MM-DD"` → `{factor_name: beta}` for rolling 12-month window |
| `residual_volatility` | `float` | Annualised standard deviation of regression residuals |
| `observations` | `int` | Number of periods used in regression |
| `model_used` | `str` | The factor model used (echoes input) |
| `frequency_used` | `str` | The frequency used (echoes input) |
| `errors` | `list[str]` | Any non-fatal warnings or errors encountered |

### factor_loadings keys by model
- `3factor`: `"Mkt-RF"`, `"SMB"`, `"HML"`
- `5factor`: above + `"RMW"`, `"CMA"`
- `6factor`: above + `"Mom"`

### Example output skeleton
```json
{
  "alpha_annualised": 0.032,
  "alpha_tstat": 2.14,
  "alpha_pvalue": 0.034,
  "factor_loadings": {
    "Mkt-RF": {"beta": 1.05, "tstat": 18.3, "pvalue": 0.0},
    "SMB":    {"beta": -0.21, "tstat": -2.1, "pvalue": 0.038},
    "HML":    {"beta": 0.08, "tstat": 0.91, "pvalue": 0.364}
  },
  "r_squared": 0.87,
  "adj_r_squared": 0.866,
  "information_ratio": 0.48,
  "rolling_betas": {
    "2023-01-31": {"Mkt-RF": 1.02, "SMB": -0.19, "HML": 0.07},
    "2023-02-28": {"Mkt-RF": 1.03, "SMB": -0.20, "HML": 0.06}
  },
  "residual_volatility": 0.067,
  "observations": 60,
  "model_used": "3factor",
  "frequency_used": "monthly",
  "errors": []
}
```
