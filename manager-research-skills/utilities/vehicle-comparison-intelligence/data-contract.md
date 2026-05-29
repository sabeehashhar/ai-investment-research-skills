# Data Contract — Vehicle Comparison Intelligence

## Required Data Concepts

| Concept | Description | Required |
|---|---|---|
| `strategy_id` | The unique identifier linking all share classes and vehicles of the same underlying strategy | Yes |
| `share_class_list` | Structured list of all share classes for the strategy; each entry includes name, type, and identifier | Yes |
| `expense_ratio` | Annual net expense ratio as a percentage of AUM, per share class | Yes |
| `load_front` | Front-end sales load percentage; 0 if none | Yes |
| `load_back` | Back-end (deferred) sales load percentage; 0 if none | Yes |
| `fee_12b1` | Annual 12b-1 distribution fee as a percentage; 0 if none | Yes |
| `min_investment` | Stated minimum initial investment in dollars | Yes |
| `share_class_type` | Categorical: Institutional / Retail / ETF / Advisor / Clean / R-class / Other | Yes |
| `etf_avg_spread` | Average bid-ask spread as a percentage of NAV (ETF vehicles only) | Conditional |
| `etf_daily_volume` | Average daily trading volume in shares or dollars (ETF vehicles only) | Conditional |
| `capital_gains_distribution_history` | Whether the vehicle has distributed taxable capital gains in the past 3 years: Yes / No / Unknown | Yes |
| `broker_availability` | Platform availability notes (sourced from analyst research or provider data) | Optional |
| `tax_efficiency_flag` | Structural tax efficiency designation: ETF / MutualFund-Institutional / MutualFund-Retail | Output |
| `vehicle_comparison_verdict` | Computed recommendation per investor profile: vehicle name + rationale | Output |

## Notes

- `share_class_list` must enumerate all vehicles linked to the same strategy, including ETF and multiple mutual fund share classes if applicable.
- `etf_avg_spread` and `etf_daily_volume` are only required for share classes with `share_class_type = ETF`.
- `vehicle_comparison_verdict` is a computed output — it is not retrieved from any data source.
- Total cost of ownership figures are computed by the skill using the formula defined in SKILL.md Step 3.
- All cost fields should reflect the most recently available annual data.
