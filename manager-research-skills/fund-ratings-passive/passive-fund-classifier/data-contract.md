# Data Contract — Passive Fund Classifier

This document defines every data concept required by the Passive Fund Classifier skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| `fund_name` | string | Full legal name of the fund or investment vehicle under review | Step 1 |
| `ticker` | string | Exchange ticker symbol for the fund | Step 1 |
| `investment_id` | string | Resolved internal investment identifier | Step 1 |
| `investment_type` | enum: ETF / Open-End Fund | Legal and exchange structure of the fund | Steps 1, 5 |
| `is_index_fund` | boolean | Flag indicating whether the fund is registered or described as an index fund | Step 2 |
| `primary_benchmark` | string | Name of the fund's declared primary benchmark index | Steps 2, 5 |
| `category` | string | Peer category assigned to the fund by the data provider | Steps 1, 5 |
| `category_group` | string | Broad category group (e.g., Equity, Fixed Income, Allocation) | Steps 3, 5 |
| `index_weighting` | string | Weighting scheme of the tracked index (e.g., market-cap, equal, factor-tilted) | Step 2 |
| `analyst_research_summary` | text | Qualitative analyst commentary on fund structure, investment process, and strategy description | Steps 2, 4 |
| `structure_type` | enum: Index Fund / Systematic-Factor / Enhanced Index | Classification of the fund's construction approach, derived from is_index_fund and analyst research | Step 2 |
| `asset_class` | enum: Equity / Fixed Income / Multi-Asset / Commodity / Currency | Primary asset class of the fund's portfolio | Step 3 |
| `strategy_type` | string | Specific equity or fixed income strategy type within the asset class (e.g., Value, Low Volatility, Broad Aggregate) | Step 4 |
| `classification_confidence` | enum: High / Medium / Low | Confidence level in the assigned structure type and strategy type, based on data consistency | Step 5 |
