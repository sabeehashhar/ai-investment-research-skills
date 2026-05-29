# Provider Template: rolling-optimization

This folder contains provider-specific configuration for the rolling-optimization skill.

## Structure

```
providers/
└── TEMPLATE.md          ← this file (public, no proprietary IDs)
```

Provider implementations containing proprietary field IDs, internal API identifiers, or
data source credentials must be placed in the gitignored `_providers-internal/` directory
and must NOT appear in this public `providers/` folder.

## What belongs here

- Generic data-source configuration with no proprietary field names or IDs
- Instructions for connecting a new data provider to this skill
- Public API endpoint patterns (without credentials)

## Adding a New Provider

1. Copy this template to `providers/<provider-name>.md`.
2. Document the provider's public API shape (base URL, auth mechanism type, response format).
3. Place all proprietary field IDs, internal dataset names, and credentials in
   `_providers-internal/<provider-name>/` (gitignored).
4. Reference the internal config path in your provider file without exposing its contents.

## Data Requirements

The rolling-optimization skill requires a provider that can supply:

| Requirement | Description |
|-------------|-------------|
| Daily price history | Adjusted closing prices for a list of ticker symbols |
| Date range filtering | Ability to specify start_date and end_date |
| Multi-ticker batch | Efficient retrieval of multiple tickers in one call |
| Full history needed | The provider must supply data for the full start_date–end_date window, including the lookback period before the first rebalance date |

## Default Provider

The default provider is **yfinance** (open-source, no credentials required).
The script `scripts/run_rolling_optimization.py` uses yfinance directly.
No additional provider configuration is needed for the default setup.

## Swapping Providers

To use a different data source:

1. Create `providers/<your-provider>.md` with public configuration.
2. Modify `scripts/run_rolling_optimization.py` to call your provider's `fetch_prices()` function
   instead of the yfinance implementation.
3. Ensure the returned DataFrame has the same structure:
   - Index: `pd.DatetimeIndex` of trading days
   - Columns: ticker symbols (strings)
   - Values: adjusted closing prices (float, total return / adjusted for dividends and splits)

## Performance Note

For long date ranges (10+ years) with many tickers, yfinance downloads may be slow.
Consider caching price data locally or using a higher-throughput provider for production use.
