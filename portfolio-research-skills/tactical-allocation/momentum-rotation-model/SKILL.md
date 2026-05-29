# momentum-rotation-model

## Purpose
Backtest a momentum-based rotation strategy that periodically ranks a universe of assets by trailing momentum and holds the top N performers, rebalancing on a monthly or quarterly schedule.

## Trigger Phrases
- "Run a momentum rotation strategy"
- "Backtest momentum rotation across [list of ETFs]"
- "12-1 momentum rotation model"
- "Which assets have the best momentum?"
- "Top N momentum portfolio"
- "Dual momentum / relative momentum"
- "Momentum ranking backtest"
- "Sector rotation using momentum"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- `universe_tickers` (list) — the assets to rank and rotate among (e.g. sector ETFs, country ETFs, asset class ETFs)
- `lookback_months` (int, default 12) — momentum lookback window (calendar months from today-skip to today-skip-lookback)
- `skip_months` (int, default 1) — number of most-recent months to exclude from momentum calc (standard to skip last month to avoid short-term reversal)
- `top_n` (int) — how many assets to hold at each rebalance
- `rebalance_frequency` (str) — "monthly" or "quarterly"
- `start_date` / `end_date` (strings) — backtest window
- `initial_value` (float, default 10000) — starting portfolio value

### Step 2 — Run Script
Execute `scripts/run_momentum_rotation.py` with inputs as JSON.

The script:
- Downloads all universe tickers via yfinance
- At each rebalance date (monthly or quarterly), computes momentum score for each asset:
  - Score = total return from (date − lookback_months) to (date − skip_months)
- Ranks assets by score, selects top_n with equal weights
- Holds that portfolio until the next rebalance
- Tracks portfolio value, computes full backtest statistics

### Step 3 — Parse Script Output
Extract from the JSON output:
- `portfolio_return_series` — dict date→portfolio value
- `holdings_history` — dict date→list of held tickers at each rebalance
- `momentum_scores_history` — dict date→{ticker→score} at each rebalance
- `cagr` — compound annual growth rate of the strategy
- `sharpe` — annualised Sharpe ratio (assuming 0% risk-free rate by default)
- `max_drawdown` — maximum peak-to-trough drawdown
- `avg_monthly_turnover` — average fraction of portfolio turned over each rebalance

### Step 4 — Generate Chart
Render an area/stacked chart:
1. **Left panel — Rotating allocations**: stacked area chart showing portfolio allocation by ticker over time (x-axis: date, y-axis: allocation 0–100%), with each asset assigned a distinct colour
2. **Right panel — Cumulative return comparison**: line chart showing (a) momentum rotation strategy and (b) equal-weight of the full universe, both indexed to 100 at start

### Step 5 — Narrative
Write a strategy analysis covering:
- **Performance vs equal-weight benchmark**: CAGR, Sharpe, max drawdown comparison
- **Average turnover**: typical number of holdings changed per rebalance, and implied trading activity
- **Hit rate**: fraction of rebalance periods where the momentum selection outperformed the median asset
- **Most frequently held assets**: which tickers dominated the top-N selections
- **Key observations**: any concentration risk, drawdown events, or parameter sensitivity notes

## Notes
- If `top_n` >= len(universe_tickers), warn the user that the strategy degenerates to equal-weight.
- For universes with fewer than 5 tickers, note limited diversification.
- Momentum scores can be negative (all assets falling); the model still holds the least-bad performers — optionally add an absolute momentum filter if requested.
