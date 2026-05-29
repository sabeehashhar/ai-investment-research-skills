# Data Contract: asset-correlation-analysis

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tickers` | `list[str]` | Yes | — | List of ticker symbols to analyse (minimum 2) |
| `lookback_period` | `str` | No | `"5y"` | Lookback period: `"1y"`, `"3y"`, `"5y"`, `"10y"` |
| `rolling_window` | `int` | No | `3` | Rolling window in months for pairwise rolling correlations |
| `return_frequency` | `str` | No | `"monthly"` | Return computation frequency: `"daily"` or `"monthly"` |

---

## Outputs

```json
{
  "correlation_matrix": {
    "AAPL": {
      "AAPL": 1.0,
      "MSFT": 0.8234,
      "BND": -0.1234,
      "GLD": 0.0512
    },
    "MSFT": {
      "AAPL": 0.8234,
      "MSFT": 1.0,
      "BND": -0.0934,
      "GLD": 0.0389
    },
    "BND": {
      "AAPL": -0.1234,
      "MSFT": -0.0934,
      "BND": 1.0,
      "GLD": 0.2134
    },
    "GLD": {
      "AAPL": 0.0512,
      "MSFT": 0.0389,
      "BND": 0.2134,
      "GLD": 1.0
    }
  },
  "rolling_correlations": {
    "AAPL/MSFT": {
      "2020-01-31": 0.8123,
      "2020-02-29": 0.8456,
      "...": "..."
    },
    "AAPL/BND": {
      "2020-01-31": -0.0923,
      "...": "..."
    }
  },
  "top_correlated_pairs": [
    {"pair": "AAPL/MSFT", "correlation": 0.8234, "interpretation": "high"},
    {"pair": "BND/GLD", "correlation": 0.2134, "interpretation": "low"},
    {"pair": "MSFT/GLD", "correlation": 0.0389, "interpretation": "negligible"}
  ],
  "bottom_correlated_pairs": [
    {"pair": "AAPL/BND", "correlation": -0.1234, "interpretation": "low negative"},
    {"pair": "MSFT/BND", "correlation": -0.0934, "interpretation": "negligible negative"}
  ],
  "mean_pairwise_correlation": 0.2341,
  "median_pairwise_correlation": 0.1823,
  "tickers_used": ["AAPL", "MSFT", "BND", "GLD"],
  "tickers_dropped": [],
  "lookback_period": "5y",
  "start_date": "2019-01-01",
  "end_date": "2023-12-31",
  "return_frequency": "monthly",
  "rolling_window_months": 3,
  "n_observations": 60
}
```

### Output Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `correlation_matrix` | `dict[str, dict[str, float]]` | Full Pearson correlation matrix for all tickers |
| `rolling_correlations` | `dict[str, dict[str, float]]` | Rolling Pearson correlations per pair (`"TICKER1/TICKER2"` key format), date → correlation |
| `top_correlated_pairs` | `list[dict]` | Asset pairs ranked by highest (most positive) correlation, excluding diagonal |
| `bottom_correlated_pairs` | `list[dict]` | Asset pairs ranked by lowest (most negative / least correlated) values |
| `top_correlated_pairs[].interpretation` | `str` | Qualitative label: `"very high"` (>0.8), `"high"` (0.6–0.8), `"moderate"` (0.3–0.6), `"low"` (0.1–0.3), `"negligible"` (<0.1), with `"negative"` suffix for negative values |
| `mean_pairwise_correlation` | `float` | Mean of all off-diagonal correlation values (upper triangle only to avoid double-counting) |
| `median_pairwise_correlation` | `float` | Median of all off-diagonal correlation values |
| `n_observations` | `int` | Number of return observations used for the full-period correlation |

---

## Notes
- Pearson correlation is used throughout. For heavy-tailed return distributions, Spearman rank correlation may be more robust — this is not currently computed by default.
- Correlation is not causation. High correlation between two assets does not imply a common driver.
- Rolling correlations use a minimum of `rolling_window` non-null observations; windows with fewer data points are excluded.
- `top_correlated_pairs` and `bottom_correlated_pairs` consider only the upper triangle of the matrix (each pair appears once).
- Pair keys in `rolling_correlations` are formatted as `"TICKER1/TICKER2"` in alphabetical order.
