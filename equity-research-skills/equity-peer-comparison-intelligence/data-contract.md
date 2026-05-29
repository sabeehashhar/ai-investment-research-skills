# Data Contract — Equity Peer Comparison Intelligence

All concepts are provider-agnostic. Field IDs and tool names are defined in the relevant `providers/` adapter file.

| Concept Name | Type | Description |
|---|---|---|
| `pe_current` | numeric | Current trailing twelve-month price-to-earnings ratio for the target stock |
| `pe_5yr_avg` | numeric | 5-year average trailing P/E ratio for the target stock |
| `pb_current` | numeric | Current price-to-book ratio for the target stock |
| `pb_5yr_avg` | numeric | 5-year average price-to-book ratio for the target stock |
| `pfcf_ttm` | numeric | Trailing twelve-month price-to-free-cash-flow ratio |
| `price_to_sales_ttm` | numeric | Trailing twelve-month price-to-sales ratio |
| `pe_forward` | numeric | Forward price-to-earnings ratio based on next-twelve-months earnings estimate |
| `star_rating` | integer (1–5) | Analyst overall star rating for the target stock |
| `price_to_fair_value` | numeric | Ratio of current market price to analyst fair value estimate |
| `roe_rank_industry` | numeric (percentile) | Target stock's return on equity ranked within its industry peer group |
| `roa_rank_industry` | numeric (percentile) | Target stock's return on assets ranked within its industry peer group |
| `sector` | string | Morningstar or GICS sector classification for the target stock |
| `industry` | string | Industry classification for the target stock (sub-sector level) |
| `style_box` | string | Morningstar Style Box category (e.g., Large Value, Mid Growth) |
| `market_cap` | numeric (USD millions) | Market capitalisation of the target stock |
| `peer_pe_median` | numeric | Median trailing P/E ratio across the identified peer set |
| `peer_pb_median` | numeric | Median price-to-book ratio across the identified peer set |
| `peer_star_rating_median` | numeric | Median analyst star rating across the identified peer set |
| `peer_price_to_fv_median` | numeric | Median price-to-fair-value ratio across the identified peer set |
