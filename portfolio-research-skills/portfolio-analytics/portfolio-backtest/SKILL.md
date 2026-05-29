# Skill: portfolio-backtest

## Purpose
Backtest a user-defined multi-asset portfolio over a historical period with periodic rebalancing. Compare performance against a benchmark. Produce a growth-of-$10k chart, key risk-adjusted metrics, and a concise narrative summary.

---

## Inputs
See `data-contract.md` for full schema. Key inputs:
- `tickers` — list of ticker symbols (e.g., `["AAPL", "MSFT", "BND"]`)
- `weights` — list of floats that sum to 1.0 (e.g., `[0.4, 0.4, 0.2]`)
- `start_date` — backtest start in `YYYY-MM-DD` format
- `end_date` — backtest end in `YYYY-MM-DD` format
- `rebalance_frequency` — `"monthly"`, `"quarterly"`, or `"annual"`
- `benchmark` — ticker string for comparison (default: `"SPY"`)
- `initial_value` — starting portfolio value in USD (default: `10000`)

---

## Workflow

### Step 1: Validate Inputs
- Confirm `weights` sum to 1.0 (allow ±0.001 tolerance).
- Confirm `len(tickers) == len(weights)`.
- Confirm `start_date < end_date`.
- If validation fails, return an error message to the user before proceeding.

### Step 2: Run the Backtest Script
Execute `scripts/run_portfolio_backtest.py` with the provided inputs:

```
python scripts/run_portfolio_backtest.py \
  --tickers [comma-separated tickers] \
  --weights [comma-separated weights] \
  --start [start_date] \
  --end [end_date] \
  --rebalance [rebalance_frequency] \
  --benchmark [benchmark] \
  --initial-value [initial_value]
```

Parse the JSON output from stdout.

### Step 3: Build the Growth-of-$10k Chart
Using `growth_series` and the equivalent benchmark series from the JSON output:
- Line chart with two series: portfolio (primary color) and benchmark (secondary color)
- X-axis: dates; Y-axis: dollar value
- Label the final values on the chart
- Title: "Growth of $[initial_value] — [start_date] to [end_date]"

### Step 4: Build the Monthly Returns Table
From `monthly_returns` in the output:
- Display as a calendar grid (years as rows, months as columns)
- Color-code positive returns green, negative returns red
- Show portfolio and benchmark side by side if space permits

### Step 5: Format the Metrics Summary
Present a clean metrics table:

| Metric | Portfolio | Benchmark |
|--------|-----------|-----------|
| CAGR | | |
| Sharpe Ratio | | |
| Sortino Ratio | | |
| Max Drawdown | | |
| Calmar Ratio (CAGR / Max DD) | | |
| Final Value | | |

### Step 6: Write the Narrative
Write 3–4 sentences covering:
1. Overall return outcome (portfolio CAGR vs benchmark CAGR)
2. Risk-adjusted performance (Sharpe/Sortino comparison)
3. Worst drawdown experience
4. One key observation (e.g., best/worst period, notable divergence from benchmark)

Keep the tone factual and analytical. Avoid forward-looking statements.

---

## Output
- JSON data (from script)
- Growth-of-$10k line chart
- Monthly returns calendar grid
- Metrics comparison table
- 3–4 sentence narrative

---

## Error Handling
- If a ticker returns no price data, report it to the user and remove it from the backtest (renormalize weights).
- If the date range results in fewer than 12 monthly observations, warn the user that results may not be statistically meaningful.
- If the benchmark ticker is not found, fall back to equal-weight portfolio-only output without benchmark comparison.
