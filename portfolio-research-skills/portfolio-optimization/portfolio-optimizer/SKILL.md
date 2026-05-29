# Skill: portfolio-optimizer

## Purpose
Find the mathematically optimal portfolio weights for a given set of assets under a specified objective: maximise Sharpe ratio, minimise variance, maximise return, or achieve risk parity. Compares the result to the equal-weight baseline.

## Trigger Phrases
- "optimise / optimize my portfolio for [tickers]"
- "what weights maximise Sharpe for [tickers]?"
- "find the minimum variance portfolio for [tickers]"
- "risk parity weights for [tickers]"
- "optimal allocation for [list of funds/tickers]"
- "what is the best portfolio for maximum return with [constraint]?"
- "how should I weight [tickers] to minimise risk?"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- **tickers** (list, required): e.g. `["SPY", "AGG", "GLD", "VNQ"]`
- **start_date** (required): start of estimation window
- **end_date** (required): end of estimation window
- **objective** (required): one of `max_sharpe`, `min_variance`, `max_return`, `risk_parity`
- **target_return** (optional float): for constrained optimisation (e.g. 0.10 = 10% return floor)
- **target_volatility** (optional float): for constrained optimisation (e.g. 0.15 = 15% vol ceiling)
- **min_weight** (float, default 0.0): minimum weight per asset
- **max_weight** (float, default 1.0): maximum weight per asset
- **risk_free_rate** (float, default 0.045)

### Step 2 — Run the Script
Execute `scripts/run_portfolio_optimizer.py`:

```bash
python scripts/run_portfolio_optimizer.py \
  --tickers "SPY,AGG,GLD,VNQ" \
  --start_date "2020-01-01" \
  --end_date "2024-12-31" \
  --objective "max_sharpe" \
  --min_weight 0.05 \
  --max_weight 0.60 \
  --risk_free_rate 0.045
```

Optional arguments:
```bash
  --target_return 0.10
  --target_volatility 0.15
```

The script prints a JSON object to stdout. Parse and store the result.

### Step 3 — Parse Output
From the JSON output, extract:
- `optimal_weights`: dict of ticker → weight
- `expected_return`: float
- `expected_volatility`: float
- `sharpe_ratio`: float
- `optimization_status`: string (success / failure message)
- `objective_value`: float (the optimised objective value)
- `equal_weight_comparison`: comparison portfolio stats
- `asset_names`, `annual_returns`, `annual_volatilities`

### Step 4 — Build Chart
Create a horizontal bar chart:
- **Y-axis**: asset tickers
- **X-axis**: portfolio weight (0% to 100%)
- **Bars**: optimal weights in the primary colour scheme
- **Overlay**: equal-weight reference line (or second set of bars in lighter shade)
- **Annotation**: label each bar with its weight value
- Title: "Optimal Portfolio Weights — [objective] — [tickers joined]"

Use the `mcp__visualize__show_widget` tool to render this as an interactive HTML chart.

### Step 5 — Generate Narrative
Write a concise 3–4 paragraph narrative:

1. **Objective summary**: what was optimised, key constraints applied, date range used.
2. **Optimal allocation**: walk through the top 3 positions by weight, explaining why each asset
   contributes to the objective (e.g. low vol contribution for min-variance, high Sharpe for max-Sharpe).
3. **Active bets vs equal weight**: which assets are overweighted / underweighted vs equal weight,
   and by how much? What does this tell us about the asset's role in the portfolio?
4. **Caveats**: note that historical estimates drive the result; out-of-sample performance may differ.
   Flag any extreme concentration (single asset >50%) as a potential risk.

### Step 6 — Present Results
Present in order:
1. Optimal portfolio stats table (return, vol, Sharpe, objective value)
2. Side-by-side weight comparison: optimal vs equal-weight
3. The weight chart
4. The narrative

## Error Handling
- If objective is `max_return` without a `target_volatility` constraint, add one automatically
  (default to 150% of the min-variance portfolio volatility) and inform the user.
- If the scipy optimiser does not converge (`optimization_status` contains "failed"), report the
  issue and fall back to the equal-weight portfolio as a safe result.
- If `target_return` is infeasible (exceeds the maximum achievable return given constraints),
  return an error explaining the bound and suggest a lower target.
- If fewer than 2 tickers are provided, return an error.

## Objective Definitions

| Objective | What is minimised/maximised |
|-----------|-----------------------------|
| `max_sharpe` | Maximise (return − risk_free_rate) / volatility |
| `min_variance` | Minimise portfolio variance |
| `max_return` | Maximise return subject to a volatility ceiling |
| `risk_parity` | Minimise sum of squared differences between each asset's risk contribution |

## Notes
- All weights sum to 1.0 (fully invested).
- Annualisation uses 252 trading days per year.
- Risk parity uses marginal risk contributions: RC_i = w_i * (Σw)_i / σ_p.
