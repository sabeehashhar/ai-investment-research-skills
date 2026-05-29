# Data Contract — Equity Comparable Companies Intelligence

All concepts are provider-agnostic. Field IDs and tool names are defined in the relevant `providers/` adapter file.

| Concept Name | Type | Description |
|---|---|---|
| `ticker_sector` | string | Sector classification of the target stock |
| `ticker_industry` | string | Industry classification of the target stock (sub-sector level) |
| `ticker_market_cap` | numeric (USD millions) | Market capitalisation of the target stock, used to define the peer size band |
| `ticker_moat` | string | Analyst economic moat rating of the target stock: Wide / Narrow / None |
| `ticker_style_box` | string | Morningstar Style Box classification of the target stock (e.g., Large Value, Mid Growth) |
| `peer_tickers_list` | list of strings | List of peer company tickers identified by the screener as comparable to the target stock |
| `peer_star_ratings` | list of numerics (1–5) | Analyst star ratings for each company in the peer set |
| `peer_price_to_fv` | list of numerics | Price-to-fair-value ratios for each company in the peer set |
| `peer_pe_forward` | list of numerics | Forward price-to-earnings ratios for each company in the peer set |
| `peer_pb` | list of numerics | Price-to-book ratios for each company in the peer set |
| `peer_roe` | list of numerics (%) | Return on equity for each company in the peer set |
| `peer_net_margin` | list of numerics (%) | Net profit margin for each company in the peer set |
| `peer_eps_growth_3yr` | list of numerics (%) | 3-year historical EPS growth rate for each company in the peer set |
| `peer_market_caps` | list of numerics (USD millions) | Market capitalisation for each company in the peer set |
| `comp_table_output` | string (qualitative) | Formatted side-by-side comp table including all peers, the target stock, peer medians, and any structural differentiation flags |
| `relative_rank_summary` | string (qualitative) | Summary of the target stock's percentile rank on each metric within the peer set, with positioning labels (Premium / In-Line / Discount) per metric |
