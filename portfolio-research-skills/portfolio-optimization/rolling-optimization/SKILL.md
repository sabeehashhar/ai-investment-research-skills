# Skill: rolling-optimization

## Purpose
Perform a walk-forward (rolling window) portfolio optimisation to evaluate how optimal allocations
would have evolved over time, measuring turnover, cumulative performance, and the stability of
allocations relative to a static optimised portfolio.

## Trigger Phrases
- "walk-forward / rolling optimisation for [tickers]"
- "how would the optimal portfolio have changed over time for [tickers]?"
- "backtesting portfolio rebalancing for [tickers]"
- "rolling max Sharpe / min variance over time"
- "how much turnover does dynamic rebalancing create?"
- "stacked weight chart over time for [tickers]"
- "compare rolling vs static portfolio for [tickers]"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- **tickers** (list, required): e.g. `["SPY", "AGG", "GLD", "VNQ"]`
- **start_date** (required): overall history start (must be early enough to seed the lookback window)
- **end_date** (required): overall history end
- **rebalance_frequency** (required): `monthly` or `quarterly`
- **lookback_window** (int, default 252): number of trading days used for each estimation window
- **objective** (required): `max_sharpe` or `min_variance`
- **min_weight** (float, default 0.0): minimum weight per asset
- **max_weight** (float, default 1.0): maximum weight per asset

### Step 2 — Run the Script
Execute `scripts/run_rolling_optimization.py`:

```bash
python scripts/run_rolling_optimization.py \
  --tickers "SPY,AGG,GLD,VNQ" \
  --start_date "2015-01-01" \
  --end_date "2024-12-31" \
  --rebalance_frequency "quarterly" \
  --lookback_window 252 \
  --objective "max_sharpe" \
  --min_weight 0.05 \
  --max_weight 0.60
```

The script prints a JSON object to stdout. Parse and store the result.

### Step 3 — Parse Output
From the JSON output, extract:
- `weight_history`: dict of date → {ticker → weight}
- `cumulative_return_series`: dict of date → cumulative return (starting at 1.0)
- `turnover_series`: dict of date → turnover at each rebalance
- `avg_turnover`: float, average one-way turnover per rebalance
- `rolling_sharpe`: dict of date → trailing 12-month Sharpe ratio
- `final_weights`: current (most recent) optimal weights
- `equal_weight_cumulative_return`: benchmark series
- `static_optimal_cumulative_return`: single-shot optimisation on full window, for comparison
- `summary_stats`: total return, annualised return, annualised volatility, max drawdown, Sharpe

### Step 4 — Build Chart
Create a stacked area chart using `mcp__visualize__show_widget`:
- **X-axis**: date (rebalance dates)
- **Y-axis**: portfolio weight (0% to 100%)
- **Series**: one stacked area per ticker (colour-coded)
- **Title**: "Rolling Optimal Weights Over Time — [objective] — [tickers joined]"
- **Secondary panel**: line chart of cumulative returns for rolling optimal, equal weight, and
  static optimal (three lines)
- Make it interactive: hover tooltip shows exact weights per ticker at each rebalance date

### Step 5 — Generate Narrative
Write a 4–5 paragraph narrative:

1. **Methodology**: date range, rebalance frequency, lookback window, objective.
2. **Weight evolution**: which assets were consistently overweighted? Were there regime shifts
   where allocations changed significantly? Highlight the most volatile allocations.
3. **Turnover analysis**: average turnover per rebalance, highest-turnover periods, and the
   implied transaction cost impact (use a rough 0.05% one-way cost assumption to estimate drag).
4. **Performance vs benchmarks**: how did rolling optimal compare to static optimal and equal
   weight? Was the dynamic rebalancing worth the turnover cost?
5. **Caveats**: look-ahead bias is avoided by construction (only past data used at each step),
   but transaction costs, taxes, and liquidity constraints are not modelled. Short estimation
   windows may yield unstable optima.

### Step 6 — Present Results
Present in order:
1. Summary stats table: rolling optimal vs equal weight vs static optimal
2. Final weights table
3. Average turnover metric with cost estimate
4. The stacked weight chart (with cumulative return panel)
5. The narrative

## Error Handling
- If `start_date` to `end_date` span is less than `lookback_window` + 1 rebalance period,
  return an error asking for a longer date range.
- If the scipy optimiser fails at a particular rebalance date, fall back to equal weights at
  that date, log a warning in stderr, and continue.
- If fewer than 2 rebalance periods can be computed, return an error.
- If fewer than 2 tickers are provided, return an error.

## Rebalance Date Logic
- **Monthly**: first trading day of each calendar month
- **Quarterly**: first trading day of March, June, September, December (or January, April,
  July, October — match the natural calendar quarter start)
- At each rebalance date T, use price data from [T - lookback_window, T) to estimate
  returns and covariance, then apply the resulting weights from T to T+1 (next rebalance).

## Notes
- Turnover at date T = 0.5 * sum(|w_T - w_{T-1}|) after drift (before rebalance).
  One-way turnover = sum of weight increases (or decreases), i.e. 0.5 * L1 distance.
- Cumulative return accounts for portfolio drift between rebalance dates.
- Annualisation uses 252 trading days.
