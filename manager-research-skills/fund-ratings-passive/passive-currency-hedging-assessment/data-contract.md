# Data Contract — Passive Currency Hedging Assessment

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the passive fund share class under evaluation |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_domicile_currency` | string | The fund's base/domicile currency (ISO 4217 code, e.g., USD, GBP, EUR) |
| `benchmark_currency` | string | The currency denomination of the benchmark index |
| `share_class_currency` | string | The currency denomination of the specific share class being analyzed |
| `hedging_flag` | boolean | Whether this share class employs currency hedging |
| `hedging_methodology` | string | Description of the hedging approach (e.g., rolling 1-month forward contracts, proxy hedging) |
| `hedging_frequency` | string | How frequently the hedge is reset: Daily / Monthly / Quarterly |
| `hedging_cost_estimate` | decimal | Estimated annual cost of the hedge in basis points |
| `tracking_difference_hedged` | decimal | Tracking difference (alpha) for the hedged share class vs. hedged benchmark (%) |
| `tracking_difference_unhedged` | decimal | Tracking difference for the equivalent unhedged share class (%) |
| `hedged_vs_unhedged_spread` | decimal | Return spread between hedged and unhedged share classes over trailing 3 years (%) |
| `residual_currency_exposure_pct` | decimal | Percentage of portfolio FX exposure not covered by the hedge (%) |
| `hedged_benchmark_name` | string | The specific hedged variant of the benchmark used for performance measurement |
| `peer_avg_hedging_cost` | decimal | Average hedging cost for comparable funds in the same category and share class currency (bps) |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `currency_hedging_rating` | string | Hedge quality classification: Effective / Adequate / Developing / Concerns Identified |
| `hedging_narrative` | qualitative | 2–3 sentence summary of hedging approach, cost, and effectiveness |
