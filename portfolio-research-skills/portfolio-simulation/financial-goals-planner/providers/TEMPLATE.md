# Provider Template — financial-goals-planner

This skill is self-contained: it uses parametric assumptions (no live market data) and optionally fetches public macroeconomic data.

## Data Sources

| Source | Purpose | Access Method |
|---|---|---|
| FRED (Federal Reserve Economic Data) | Current US CPI inflation rate | REST API; requires `FRED_API_KEY` environment variable. Falls back to `inflation_rate` input if unavailable. |

## Adding a Provider

To integrate a proprietary return assumption provider (e.g. internal capital market assumptions):

1. Create `_providers-internal/<provider-name>/return-assumptions.md` (gitignored).
2. Implement a function that returns a dict with keys `mu` (float) and `sigma` (float) for each risk profile.
3. Pass `data_provider` in the input JSON.
4. Add a dispatch branch in `run_financial_goals_planner.py` that overrides the RISK_PROFILES lookup when `data_provider` matches.

## Notes
- No proprietary field IDs, database names, or API keys belong in this file.
- All provider-specific configuration must live under `_providers-internal/` (gitignored).
