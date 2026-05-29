# Provider Template: efficient-frontier-builder

This folder contains provider-specific configuration for the efficient-frontier-builder skill.

## Structure

```
providers/
└── TEMPLATE.md          ← this file (public, no proprietary IDs)
```

Provider implementations (e.g. Morningstar-specific field mappings, data source credentials, or
internal API identifiers) must be placed in the gitignored `_providers-internal/` directory
at the repository root and must NOT appear in this public `providers/` folder.

## What belongs here

- Generic data-source configuration that contains no proprietary field names or IDs
- Instructions for connecting a new data provider to this skill
- Public API endpoint patterns (without credentials)

## Adding a New Provider

1. Copy this template to `providers/<provider-name>.md`.
2. Document the provider's public API shape (base URL, auth mechanism type, response format).
3. Place all proprietary field IDs, internal dataset names, and credentials in
   `_providers-internal/<provider-name>/` (gitignored).
4. Reference the internal config path in your provider file without exposing its contents.

## Data Requirements

The efficient-frontier-builder skill requires a provider that can supply:

| Requirement | Description |
|-------------|-------------|
| Daily price history | Adjusted closing prices for a list of ticker symbols |
| Date range filtering | Ability to specify start_date and end_date |
| Multi-ticker batch | Efficient retrieval of multiple tickers in one call |

## Default Provider

The default provider is **yfinance** (open-source, no credentials required).
The script `scripts/run_efficient_frontier.py` uses yfinance directly.
No additional provider configuration is needed for the default setup.

## Swapping Providers

To use a different data source (e.g. a proprietary market data API):

1. Create `providers/<your-provider>.md` with the public configuration.
2. Modify `scripts/run_efficient_frontier.py` to call your provider's `fetch_prices()` function
   instead of the yfinance implementation.
3. Ensure the returned DataFrame has the same structure:
   - Index: `pd.DatetimeIndex` of trading days
   - Columns: ticker symbols (strings)
   - Values: adjusted closing prices (float)
