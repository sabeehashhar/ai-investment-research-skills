# Skill: portfolio-risk-analytics

## Purpose
Produce a comprehensive risk profile for a user-defined portfolio. Compute volatility, Value-at-Risk (VaR), Conditional VaR (CVaR/Expected Shortfall), drawdown statistics, beta, rolling volatility, and a correlation breakdown. Compare against a benchmark. Produce an underwater drawdown chart and a risk narrative.

---

## Inputs
See `data-contract.md` for full schema. Key inputs:
- `tickers` — list of ticker symbols
- `weights` — list of floats that sum to 1.0
- `lookback_period` — lookback window as a string: `"1y"`, `"3y"`, `"5y"`, `"10y"`, or an explicit `start_date`
- `benchmark` — comparison benchmark ticker (default: `"SPY"`)
- `confidence_levels` — list of confidence levels for VaR/CVaR (default: `[0.95, 0.99]`)

---

## Workflow

### Step 1: Validate Inputs
- Confirm weights sum to 1.0.
- Resolve `lookback_period` to a start date (e.g., `"3y"` → 3 years before today).
- If an explicit `start_date` is provided, use that instead.

### Step 2: Run the Risk Script
Execute `scripts/run_portfolio_risk_analytics.py` with the provided inputs:

```
python scripts/run_portfolio_risk_analytics.py \
  --tickers [comma-separated] \
  --weights [comma-separated] \
  --lookback [e.g. 3y] \
  --benchmark [ticker] \
  --confidence-levels 0.95,0.99
```

Parse the JSON output from stdout.

### Step 3: Fetch the Risk-Free Rate (if FRED available)
If `FRED_API_KEY` is set in the environment, the script will automatically fetch the current 3-month T-bill rate. Otherwise it defaults to 4.5% (0.045 annualised). This is used only as context — VaR/CVaR are computed from raw return distributions.

### Step 4: Build the Underwater / Drawdown Chart
Using `drawdown_series` from the JSON output:
- Area chart with the drawdown series shaded in red below zero
- X-axis: dates; Y-axis: drawdown percentage
- Mark the maximum drawdown point
- Title: "Portfolio Drawdown — [period]"

### Step 5: Build the Rolling Volatility Chart
Using `rolling_volatility_series` from the JSON output:
- Line chart of 12-month rolling annualised volatility
- If benchmark rolling vol is available, overlay it as a dashed line
- Helps visualise regime changes in portfolio risk

### Step 6: Format the Risk Metrics Table

| Metric | Portfolio | Benchmark |
|--------|-----------|-----------|
| Annualised Volatility | | |
| VaR (95%, monthly) | | |
| VaR (99%, monthly) | | |
| CVaR (95%, monthly) | | |
| CVaR (99%, monthly) | | |
| Max Drawdown | | |
| Max Drawdown Duration (days) | | |
| Beta vs Benchmark | | |

### Step 7: Present the Correlation Matrix
Display `correlation_matrix` as a colour-coded table (high correlation = warm colour, low/negative = cool colour).

### Step 8: Write the Narrative
Write 3–4 sentences covering:
1. Overall risk level (volatility vs benchmark)
2. Tail risk characteristics (VaR/CVaR interpretation)
3. Worst historical drawdown and recovery context
4. Beta interpretation (defensive vs aggressive vs market-neutral)

---

## Output
- JSON data (from script)
- Underwater drawdown area chart
- Rolling 12-month volatility line chart
- Risk metrics comparison table
- Correlation matrix table
- 3–4 sentence risk narrative

---

## Error Handling
- If fewer than 24 monthly observations are available, warn that VaR/CVaR estimates may be unreliable.
- If a ticker has no data, drop and renormalise (same as portfolio-backtest).
- If FRED is unavailable, log a warning and use the default risk-free rate of 4.5%.
