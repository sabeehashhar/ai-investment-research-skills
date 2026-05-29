# Data Contract: principal-component-analysis

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tickers` | `list[str]` | Yes | — | List of equity ticker symbols (minimum 3) |
| `lookback_period` | `str` | Yes | — | Historical lookback period (e.g. `"3y"`, `"5y"`, `"10y"`, `"2y"`) |
| `n_components` | `int` | No | `min(5, n_tickers)` | Number of principal components to extract |
| `return_frequency` | `str` | No | `"monthly"` | Return sampling: `"daily"` or `"monthly"` |

### Validation Rules
- `tickers` must have at least 3 elements.
- `n_components` must be ≥ 1 and ≤ `n_tickers`.
- `lookback_period` must be parseable (e.g. `"3y"` = 3 years back from today).

---

## Outputs

| Field | Type | Description |
|-------|------|-------------|
| `explained_variance_ratio` | `list[float]` | Fraction of total variance explained by each PC. Length = `n_components`. |
| `cumulative_explained_variance` | `list[float]` | Cumulative sum of `explained_variance_ratio`. Last element ≤ 1.0. |
| `component_loadings` | `list[dict]` | One dict per PC: `{component_id: str, loadings: {ticker → float}}` |
| `component_return_series` | `dict` | Map of `component_id → {date_str → float}` (PC return time series) |
| `n_components_for_90pct_variance` | `int` | Minimum number of PCs needed to reach cumulative explained variance ≥ 0.90 |
| `n_tickers_used` | `int` | Number of tickers successfully included in the analysis |
| `n_observations` | `int` | Number of return periods used in the analysis |
| `tickers_excluded` | `list[str]` | Tickers that could not be downloaded or had insufficient history |
| `return_frequency_used` | `str` | Echoes input `return_frequency` |
| `errors` | `list[str]` | Non-fatal warnings or errors |

### component_loadings element structure
```json
{
  "component_id": "PC1",
  "explained_variance_ratio": 0.512,
  "loadings": {
    "AAPL":  0.43,
    "MSFT":  0.41,
    "GOOGL": 0.38,
    "AMZN":  0.40,
    "JPM":   0.31,
    "GS":    0.29,
    "XOM":   0.18,
    "CVX":   0.19
  }
}
```

### Example output skeleton
```json
{
  "explained_variance_ratio": [0.512, 0.143, 0.089, 0.061, 0.044],
  "cumulative_explained_variance": [0.512, 0.655, 0.744, 0.805, 0.849],
  "component_loadings": [
    {
      "component_id": "PC1",
      "explained_variance_ratio": 0.512,
      "loadings": {"AAPL": 0.43, "MSFT": 0.41}
    }
  ],
  "component_return_series": {
    "PC1": {"2023-01-31": 0.031, "2023-02-28": -0.018},
    "PC2": {"2023-01-31": 0.012, "2023-02-28": 0.007}
  },
  "n_components_for_90pct_variance": 7,
  "n_tickers_used": 8,
  "n_observations": 60,
  "tickers_excluded": [],
  "return_frequency_used": "monthly",
  "errors": []
}
```

### Notes
- `loadings` are the signed eigenvector components. Signs are arbitrary per PC but consistent within a PC.
- PC return series are computed as the dot product of the standardised return matrix with the eigenvectors.
- A high positive loading means the asset moves strongly with the PC; high negative means it moves inversely.
