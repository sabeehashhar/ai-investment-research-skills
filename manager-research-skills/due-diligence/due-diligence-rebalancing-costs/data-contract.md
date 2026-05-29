# Data Contract — Due Diligence Rebalancing Costs

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the fund under analysis |
| `primary_benchmark` | string | The fund's stated benchmark index; used to contextualize reconstitution frequency |

---

## Retrieved Concepts — Structured

| Concept Name | Type | Description |
|---|---|---|
| `turnover_ratio` | decimal | Annual portfolio turnover as a percentage of average net assets |
| `tracking_error_3yr` | decimal | Annualized standard deviation of return differences vs. benchmark, 3-year (%) |
| `tracking_error_timeseries` | list | Rolling tracking error values over time; used to detect rebalancing spikes |

---

## Retrieved Concepts — Qualitative (from analyst research)

| Concept Name | Type | Description |
|---|---|---|
| `analyst_research_narrative` | qualitative | Primary source for replication method, reconstitution approach, and buffer rules |
| `replication_method` | qualitative | Full replication / representative sampling / synthetic (swap-based) |
| `reconstitution_frequency` | qualitative | How often the index reconstitutes: annual / quarterly / monthly / continuous |
| `buffer_banding_rules` | qualitative | Whether the fund uses tolerance bands to reduce unnecessary rebalancing turnover |
| `transition_management_approach` | qualitative | Whether the fund pre-trades or mechanically follows index reconstitution events |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `turnover_signal` | string | Consistent with index / Elevated — flag |
| `tracking_error_signal` | string | Low / Moderate / Elevated relative to asset class expectations |
| `rebalancing_cost_risk` | string | Low / Moderate / High |
| `open_items` | list | Specific questions for the fund provider on replication and rebalancing approach |
| `rebalancing_verdict` | string | Category verdict: Pass / Review / Fail |
| `rebalancing_narrative` | qualitative | 2–3 sentence summary of replication method, turnover, and primary risk |
