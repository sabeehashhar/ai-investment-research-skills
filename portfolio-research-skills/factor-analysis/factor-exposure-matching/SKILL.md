# Skill: factor-exposure-matching

## Purpose
Given a "target" portfolio and a universe of candidate instruments, find the optimal combination of candidates that most closely replicates the target portfolio's Fama-French factor exposures. Useful for replication, hedging, and portfolio substitution analysis.

## Workflow

### Step 1 — Gather inputs
Collect from the user:
- `target_tickers`: list of tickers for the target (model) portfolio
- `target_weights`: list of weights for the target portfolio (summing to 1.0)
- `candidate_tickers`: list of candidate instrument tickers to choose from
- `start_date`: analysis start date (`YYYY-MM-DD`)
- `end_date`: analysis end date (`YYYY-MM-DD`). Defaults to today.
- `max_candidates_in_solution` (optional, default 10): maximum number of candidates allowed non-zero weight in the matched portfolio

### Step 2 — Run the analysis script
Execute `scripts/run_factor_exposure_matching.py` with the collected inputs. The script:
1. Downloads price history for target and all candidates via yfinance.
2. Downloads FF 3-factor daily data from the Kenneth French Data Library and resamples to monthly.
3. Computes FF factor loadings (Mkt-RF, SMB, HML) for the target portfolio via OLS.
4. Computes FF factor loadings for each individual candidate via OLS.
5. Uses `scipy.optimize.minimize` (SLSQP) to find candidate weights minimising the sum of squared differences in factor loadings between the matched and target portfolios, subject to:
   - weights ≥ 0 (long-only)
   - weights sum to 1.0
   - at most `max_candidates_in_solution` non-zero weights (enforced via iterative relaxation)
6. Computes tracking error between the matched portfolio and target portfolio return series.
7. Prints JSON to stdout.

### Step 3 — Parse the JSON output
Key output fields:
- `matched_weights`: dict of `{ticker: weight}` for the matched portfolio
- `target_factor_loadings`: factor loadings for the target
- `matched_factor_loadings`: factor loadings for the matched portfolio
- `factor_loading_differences`: absolute difference per factor
- `tracking_error_annualised`: annualised tracking error vs target
- `r_squared_vs_target`: R² of matched portfolio returns vs target returns

### Step 4 — Visualise
Produce a radar/spider chart:
- 3 or 5 axes representing factor loadings (Mkt-RF, SMB, HML, and optionally RMW, CMA)
- Two overlaid polygons: target (solid) and matched (dashed)
- Label the axes and include a legend

### Step 5 — Narrative
Write a plain-language interpretation covering:
1. **Replication quality**: How closely does the matched portfolio replicate factor exposures? Reference the tracking error and R².
2. **Key differences**: Which factors have the largest residual mismatch? What does this mean practically?
3. **Portfolio composition**: Highlight the largest positions in the matched portfolio.
4. **Trade-offs**: Are there candidates that dominate the solution? Are any factor tilts impossible to replicate with available candidates?

## Output Format
Return:
- A table comparing target vs matched factor loadings
- The radar chart
- The matched portfolio weights table
- The narrative

## Error Handling
- If fewer than 24 monthly observations are available, warn the user.
- If a candidate cannot be downloaded, exclude it from the optimisation.
- If the optimiser does not converge, surface the error with the best feasible solution found.
- If fewer than 3 candidates have sufficient history, abort and request a broader universe.
