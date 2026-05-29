# financial-goals-planner

## Purpose
Project the probability of achieving a financial goal (retirement, house purchase, education fund, etc.) given current savings, monthly contributions, and a risk profile. Provides actionable guidance: how much more to save monthly for a 90% success rate.

## Trigger Phrases
- "Will I reach my [retirement / savings / education] goal?"
- "How likely am I to hit [amount] in [N] years?"
- "How much do I need to save per month to reach [goal]?"
- "Financial goals planning"
- "Am I on track for retirement?"
- "What's my probability of success?"
- "Savings projection with [conservative/moderate/aggressive] portfolio"
- "Shortfall analysis"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- `current_value` (float) — current portfolio/savings balance in dollars
- `monthly_contribution` (float) — amount added each month
- `goal_amount` (float) — target amount to reach
- `target_years` (int) — years until the goal
- `risk_profile` (str) — "conservative", "moderate", or "aggressive"
- `inflation_rate` (float, optional, default 0.03) — annual inflation for adjusting goal in real terms
- `num_simulations` (int, optional, default 2000)

Risk profile return/volatility assumptions (annualised):
- **Conservative**: 5% return / 8% volatility
- **Moderate**: 7% return / 12% volatility
- **Aggressive**: 9% return / 16% volatility

### Step 2 — Run Script
Execute `scripts/run_financial_goals_planner.py` with inputs as JSON.

The script:
- Optionally fetches current US inflation from FRED (requires FRED_API_KEY env var; falls back to input default)
- Runs parametric Monte Carlo (no market data needed)
- Computes success probability for the stated monthly_contribution
- Sweeps a range of monthly contribution values to produce the probability-vs-contribution curve
- Identifies the monthly contribution required for 90% success probability

### Step 3 — Parse Script Output
Extract from the JSON output:
- `probability_of_success` — for the stated monthly_contribution
- `median_terminal_value` — median portfolio value at goal date
- `required_monthly_for_90pct` — monthly savings needed for 90% success
- `shortfall_at_median` — how far the median outcome falls short of (or exceeds) the inflation-adjusted goal
- `inflation_adjusted_goal` — goal_amount restated in today's dollars at target_years
- `projection_series` — percentile paths for charting

### Step 4 — Generate Chart
Render a dual-panel chart:
1. **Left panel — Fan chart**: percentile paths (5th/25th/50th/75th/95th) over target_years, with inflation-adjusted goal as a horizontal line
2. **Right panel — Success probability curve**: probability of success (y-axis, 0–100%) vs monthly contribution (x-axis), with the stated contribution and 90%-success contribution marked

### Step 5 — Narrative
Write a plain-English assessment covering:
- **Goal status**: "On track" / "At risk" / "Off track" based on probability_of_success thresholds (>70% = on track, 40–70% = at risk, <40% = off track)
- **Median outcome vs goal**: surplus or shortfall amount and percentage
- **Recommended action**: required additional monthly savings to reach 90% success, and the percentage increase relative to current contribution
- **Inflation context**: how the real value of the goal erodes over target_years at assumed inflation
- **Risk profile note**: brief explanation of what the selected risk profile implies

## Thresholds (for Narrative)
| Probability | Status |
|---|---|
| >= 70% | On track |
| 40% – 69% | At risk — consider increasing contributions or adjusting goal |
| < 40% | Off track — significant action required |
