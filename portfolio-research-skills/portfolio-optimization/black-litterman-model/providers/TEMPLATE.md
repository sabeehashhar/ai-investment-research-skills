# Provider Template: black-litterman-model

This folder contains provider-specific configuration for the black-litterman-model skill.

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

The black-litterman-model skill requires two classes of provider:

### 1. Price / Covariance Provider

| Requirement | Description |
|-------------|-------------|
| Daily price history | Adjusted closing prices for a list of ticker symbols |
| Date range filtering | Ability to specify start_date and end_date |
| Multi-ticker batch | Efficient retrieval of multiple tickers in one call |

Default: **yfinance** (open-source, no credentials required).

### 2. Analyst Views Provider (optional, enhances the model)

| Requirement | Description |
|-------------|-------------|
| Analyst fair value estimate | Point estimate of intrinsic value per share |
| Current / recent price | To compute implied expected return = FV/P − 1 |
| Fair value uncertainty rating | To calibrate view confidence (Low/Medium/High/Very High/Extreme) |

The analyst views integration is performed by the agent (not the Python script) via MCP tool
calls. The Python script receives pre-computed views as a JSON argument. No proprietary field
IDs are embedded in the script.

Field ID mappings for specific research data providers (e.g., which data point code corresponds
to "fair value estimate" or "uncertainty rating") must be documented in
`_providers-internal/<provider-name>/field-mappings.md` (gitignored).

## Default Setup

For the default configuration:
- Price data: yfinance (no configuration needed)
- Analyst views: provided by the agent via the appropriate MCP tool before calling the script

## Swapping the Price Provider

To use a different data source:

1. Create `providers/<your-provider>.md` with public configuration.
2. Modify `scripts/run_black_litterman.py` to call your provider's `fetch_prices()` function.
3. Ensure the returned DataFrame has the same structure:
   - Index: `pd.DatetimeIndex` of trading days
   - Columns: ticker symbols (strings)
   - Values: adjusted closing prices (float)

## Swapping the Analyst Views Provider

To use a different source for analyst views:

1. Update the agent workflow in SKILL.md Step 2 to describe how to call your provider.
2. Document the field ID mappings in `_providers-internal/<provider-name>/field-mappings.md`.
3. Map uncertainty ratings to the confidence scale [0, 1] as documented in SKILL.md Step 2d.
