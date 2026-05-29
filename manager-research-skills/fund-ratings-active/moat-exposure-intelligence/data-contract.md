# Data Contract — Moat Exposure Intelligence

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the equity fund under analysis |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `wide_moat_pct` | decimal | Percentage of portfolio assets in companies with a wide competitive moat (%) |
| `narrow_moat_pct` | decimal | Percentage of portfolio assets in companies with a narrow competitive moat (%) |
| `no_moat_pct` | decimal | Percentage of portfolio assets in companies with no recognized competitive moat (%) |
| `moat_not_rated_pct` | decimal | Percentage of portfolio assets in companies not covered or rated for moat (%) |
| `moat_portfolio_date` | date | As-of date for the moat distribution data |
| `benchmark_wide_moat_pct` | decimal | Wide moat percentage for the fund's benchmark index (%) |
| `benchmark_narrow_moat_pct` | decimal | Narrow moat percentage for the fund's benchmark index (%) |
| `benchmark_no_moat_pct` | decimal | No moat percentage for the fund's benchmark index (%) |
| `wide_moat_pct_3yr_avg` | decimal | Average wide moat portfolio exposure over the trailing 3 years (%) |
| `moat_trend` | string | Directional change in wide moat exposure over trailing 12 months: Increasing / Stable / Decreasing |
| `top_wide_moat_holdings` | list | Top 5 holdings by weight in the wide moat category: name and portfolio weight |
| `top_no_moat_holdings` | list | Top 5 holdings by weight in the no moat category: name and portfolio weight |
| `wide_moat_return_contribution` | decimal | Estimated return contribution from the wide moat cohort over trailing 3 years (%) |
| `no_moat_return_contribution` | decimal | Estimated return contribution from the no moat cohort over trailing 3 years (%) |

---

## Computed Concepts

| Concept Name | Type | Description |
|---|---|---|
| `wide_moat_active_weight` | decimal | wide_moat_pct minus benchmark_wide_moat_pct (percentage points) |
| `narrow_moat_active_weight` | decimal | narrow_moat_pct minus benchmark_narrow_moat_pct (percentage points) |
| `no_moat_active_weight` | decimal | no_moat_pct minus benchmark_no_moat_pct (percentage points) |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `quality_orientation` | string | Portfolio quality classification: Quality-Focused / Balanced Quality / Blend / Value/Opportunistic |
| `process_consistency` | string | Process alignment rating: Consistent / Modest Drift / Significant Drift / Inconsistent |
| `moat_narrative` | qualitative | 2–3 sentence characterization of quality positioning and process consistency |
