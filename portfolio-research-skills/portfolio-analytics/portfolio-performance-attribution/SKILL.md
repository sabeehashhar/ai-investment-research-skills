# Skill: portfolio-performance-attribution

## Purpose
Perform Brinson-Hood-Beebower (BHB) performance attribution on a portfolio relative to a benchmark. Decompose active return into allocation effect, selection effect, and interaction effect at the individual holding level. Identify top contributors and detractors.

---

## Inputs
See `data-contract.md` for full schema. Key inputs:
- `tickers` — portfolio holding tickers
- `weights` — portfolio weights (sum to 1.0)
- `benchmark` — either a single ticker string (e.g. `"SPY"`) or a dict of `{ticker: weight}` for a custom benchmark
- `start_date` — attribution period start (`YYYY-MM-DD`)
- `end_date` — attribution period end (`YYYY-MM-DD`)

---

## Workflow

### Step 1: Validate Inputs
- Confirm portfolio weights sum to 1.0.
- If `benchmark` is a dict, confirm benchmark weights sum to 1.0.
- Confirm `start_date < end_date`.

### Step 2: Resolve the Benchmark
- If `benchmark` is a single ticker (e.g. `"SPY"`), the script creates an implicit benchmark using the same tickers as the portfolio with their proportional weights as benchmark weights. This is a simplified BHB (holding-level attribution) — appropriate when the user wants to understand each holding's contribution to active return vs. a simple cap-weighted benchmark of the same holdings.
- If `benchmark` is a dict `{ticker: weight}`, it is used directly. Any holdings in the portfolio but not in the benchmark get a benchmark weight of 0, and vice versa.
- Note to user: for true sector-level BHB (e.g., GICS sector allocation vs. SPY sector weights), a sector-level benchmark weight file is needed. This simplified version operates at the security level.

### Step 3: Run the Attribution Script
Execute `scripts/run_portfolio_performance_attribution.py`:

```
python scripts/run_portfolio_performance_attribution.py \
  --tickers [comma-separated] \
  --weights [comma-separated] \
  --benchmark-tickers [comma-separated] \
  --benchmark-weights [comma-separated] \
  --start [start_date] \
  --end [end_date]
```

Parse the JSON output from stdout.

### Step 4: Build the Attribution Bar Chart
Using `attribution_table` from the output, create a stacked horizontal bar chart:
- One bar per holding
- Each bar split into three segments: allocation effect (blue), selection effect (orange), interaction effect (grey)
- Sort bars by `total_effect` descending (top contributors at top)
- X-axis: effect in percentage points (multiply decimal by 100 for display)
- Title: "BHB Attribution by Holding — [start_date] to [end_date]"

### Step 5: Format the Attribution Table
Display a table with columns:
- Ticker, Portfolio Weight, Benchmark Weight, Active Weight
- Portfolio Return, Benchmark Return, Relative Return
- Allocation Effect, Selection Effect, Interaction Effect, Total Effect

Sort by Total Effect descending. Highlight green for positive total effect, red for negative.

### Step 6: Write the Narrative
Write 3–4 sentences covering:
1. Total active return vs benchmark (portfolio return minus benchmark return)
2. Primary driver: was active return driven mostly by allocation, selection, or interaction?
3. Top 2 contributors and top 2 detractors by total effect
4. One insight about the nature of the outperformance/underperformance

---

## Output
- JSON data (from script)
- Stacked horizontal bar chart (allocation / selection / interaction per holding)
- Attribution table
- 3–4 sentence narrative

---

## Error Handling
- If a portfolio holding has no price history, drop it and warn the user.
- If the period is less than 1 month, warn that attribution may not be meaningful.
- If benchmark is a single ticker not found in yfinance, fall back to equal-weight benchmark of portfolio holdings.
