# monte-carlo-simulation

## Purpose
Run Monte Carlo simulations on a portfolio to project future wealth paths, assess probability of reaching a target value, and estimate ruin probability under withdrawal scenarios.

## Trigger Phrases
- "Run a Monte Carlo simulation on my portfolio"
- "What is the probability of reaching [target] in [N] years?"
- "Simulate portfolio outcomes over [N] years"
- "Show me the range of outcomes for my portfolio"
- "Monte Carlo projection"
- "Probability of ruin / portfolio lasting [N] years"
- "Fan chart for my portfolio"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- `tickers` (list, optional) and `weights` (list) — if provided, estimate return/vol/correlation from historical price data
- `expected_returns` (dict, optional override) — e.g. `{"SPY": 0.08, "AGG": 0.03}`
- `volatilities` (dict, optional override)
- `correlation_matrix` (dict of dicts, optional override)
- `years` (int) — simulation horizon
- `num_simulations` (int, default 1000)
- `initial_value` (float) — starting portfolio value in dollars
- `annual_contribution` (float, default 0) — annual cash added at end of each year
- `withdrawal_rate` (float, default 0) — annual withdrawal as fraction of portfolio (e.g. 0.04 = 4% SWR)
- `target_value` (float, optional) — goal threshold for probability calculation
- `start_date` / `end_date` (strings, optional) — window for historical parameter estimation

### Step 2 — Run Simulation Script
Execute `scripts/run_monte_carlo_simulation.py` with the collected inputs serialised as a JSON argument or via stdin.

The script uses:
- yfinance to fetch historical prices (if tickers provided)
- Cholesky decomposition to generate correlated asset returns
- Geometric Brownian Motion: S_{t+1} = S_t * exp((mu - sigma²/2)*dt + sigma*sqrt(dt)*Z)
- Annual contributions added at end of each period
- Annual withdrawals deducted at end of each period (portfolio goes to zero = ruin event)

### Step 3 — Parse Script Output
The script prints a single JSON object to stdout. Parse and extract:
- `percentile_paths` — dict mapping percentile (5, 25, 50, 75, 95) to list of annual portfolio values
- `probability_of_reaching_target` — float (0–1), or null if no target specified
- `probability_of_ruin` — float (0–1), or null if no withdrawal specified
- `median_terminal_value` — float
- `mean_terminal_value` — float
- `cagr_median` — annualised growth rate at median
- `paths_summary_stats` — dict with std_terminal, min_terminal, max_terminal

### Step 4 — Generate Fan Chart
Render an HTML/canvas fan chart showing:
- X-axis: years (0 to N)
- Y-axis: portfolio value in dollars
- Five shaded bands between percentile paths (5th–25th, 25th–50th, 50th–75th, 75th–95th, 95th)
- Median path as a bold line
- Horizontal dashed line at `target_value` if specified
- Initial value marker at year 0
- Legend identifying each band

### Step 5 — Narrative
Write a concise narrative covering:
- **Probability of success**: chance of reaching target value (if applicable)
- **Range of outcomes**: median terminal value vs 5th/95th percentile outcomes
- **Ruin risk**: if withdrawal_rate specified, state probability of portfolio depletion
- **Key scenarios**: best-case (95th), base-case (50th), stress-case (5th) terminal values
- **CAGR context**: implied median annualised return vs assumed inputs

## Notes
- If neither tickers nor explicit return/vol inputs are provided, prompt the user for at least one.
- For correlated multi-asset portfolios, always use Cholesky decomposition — never assume independence.
- Cap withdrawal scenarios: once portfolio value reaches zero, it stays at zero (no negative balances).
- All monetary outputs are in nominal (not inflation-adjusted) dollars unless the user requests real terms.
