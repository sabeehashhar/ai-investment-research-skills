# Skill: asset-correlation-analysis

## Purpose
Compute the correlation matrix for a list of assets, identify the most and least correlated pairs, compute rolling pairwise correlations to track changes over time, and produce a heatmap and diversification narrative.

---

## Inputs
See `data-contract.md` for full schema. Key inputs:
- `tickers` — list of ticker symbols to analyse (minimum 2)
- `lookback_period` — history window (e.g. `"5y"`, `"3y"`, `"1y"`)
- `rolling_window` — rolling correlation window in trading days (default: `60`; applied after resampling to monthly, so 60 trading days ≈ 3 months)
- `return_frequency` — `"daily"` or `"monthly"` (default: `"monthly"`)

---

## Workflow

### Step 1: Validate Inputs
- Confirm at least 2 tickers are provided.
- Confirm `lookback_period` is a valid format (`"1y"`, `"3y"`, `"5y"`, `"10y"`).

### Step 2: Run the Correlation Script
Execute `scripts/run_asset_correlation_analysis.py`:

```
python scripts/run_asset_correlation_analysis.py \
  --tickers [comma-separated] \
  --lookback [e.g. 5y] \
  --rolling-window [int, in months] \
  --return-frequency [daily|monthly]
```

Parse the JSON output from stdout.

### Step 3: Build the Correlation Heatmap
Using `correlation_matrix` from the JSON output:
- Render as a colour-coded matrix table
  - Dark blue = strong positive correlation (close to 1.0)
  - White = no correlation (close to 0)
  - Dark red = negative correlation (close to -1.0)
- Label each cell with the correlation value rounded to 2 decimal places
- Bold the diagonal (always 1.00)
- Title: "Correlation Matrix — [period] [return_frequency] returns"

### Step 4: Build the Rolling Correlation Chart
Using `rolling_correlations` from the output:
- Line chart with one line per asset pair
- X-axis: dates; Y-axis: Pearson correlation coefficient (-1 to 1)
- Add a horizontal dashed line at 0 for reference
- If there are more than 6 pairs, show only the top 3 most correlated and bottom 3 least correlated pairs
- Title: "Rolling [window]-Month Correlations"

### Step 5: Format the Ranked Correlation Tables

**Most correlated pairs** (potential concentration risk):

| Pair | Correlation | Interpretation |
|------|-------------|----------------|
| AAPL / MSFT | 0.87 | High — similar tech factor exposure |

**Least correlated pairs** (diversification benefit):

| Pair | Correlation | Interpretation |
|------|-------------|----------------|
| BND / AAPL | -0.12 | Low — potential diversifier |

### Step 6: Write the Narrative
Write 3–4 sentences covering:
1. Overall diversification assessment (mean pairwise correlation: low < 0.3, moderate 0.3–0.6, high > 0.6)
2. Most concerning correlated pair (names and value)
3. Best diversifying pair
4. Any time-varying patterns visible in rolling correlations (e.g. correlations spiked during 2020 crisis)

---

## Output
- JSON data (from script)
- Correlation heatmap (colour table)
- Rolling pairwise correlation line chart
- Ranked correlation tables
- 3–4 sentence diversification narrative

---

## Error Handling
- If a ticker has no data in the requested window, drop it and warn the user.
- If fewer than 2 tickers remain after dropping, return an error.
- If rolling window > available history, produce a static correlation only (no rolling chart).
