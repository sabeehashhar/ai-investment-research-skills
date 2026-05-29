# Data Contract — Due Diligence Implementation Quality

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the ETF under evaluation |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `tracking_error_3yr` | decimal | Annualized standard deviation of return differences between fund and benchmark over 3 years (%) |
| `tracking_error_1yr` | decimal | Annualized standard deviation of return differences over 1 year (%) |
| `tracking_difference_3yr` | decimal | Annualized fund return minus benchmark return over 3 years (%; negative = fund lagged index) |
| `tracking_difference_1yr` | decimal | Fund return minus benchmark return over 1 year (%) |
| `alpha_1yr` | decimal | Jensen's alpha vs. category benchmark over trailing 12 months (%; proxy for tracking difference where direct TD is unavailable) |
| `alpha_3yr` | decimal | Jensen's alpha vs. category benchmark over trailing 3 years, annualized (%) |
| `alpha_5yr` | decimal | Jensen's alpha vs. category benchmark over trailing 5 years, annualized (%) |
| `r_squared_3yr` | decimal | R-squared vs. category benchmark over 3 years — % of fund variance explained by benchmark (%) |
| `beta_3yr` | decimal | Fund beta vs. category benchmark over 3 years |
| `replication_method` | string | Fund replication approach: Full Physical / Sampling / Synthetic |
| `securities_lending_revenue` | decimal | Annual income returned to fund from securities lending program (% of AUM) |
| `expense_ratio_prospectus` | decimal | Net expense ratio as filed in the most recent prospectus (%) |
| `primary_benchmark` | string | The fund's stated benchmark index name |
| `category_benchmark` | string | The benchmark the data provider uses for metric calculations (may differ from primary benchmark) |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `benchmark_match_flag` | boolean | Whether primary_benchmark and category_benchmark are the same (or substantially equivalent) index |
| `td_vs_fee_gap` | decimal | tracking_difference_3yr minus (−expense_ratio_prospectus); negative = worse than fee, positive = better than fee |
| `implementation_quality_rating` | string | Overall rating: Excellent / Good / Adequate / Concerns Identified |
| `implementation_quality_narrative` | qualitative | 2–3 sentence summary; leads with benchmark caveat if mismatch is present |
