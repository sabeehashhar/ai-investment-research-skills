# Data Contract — Equity Growth Intelligence

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `stock_ticker` | string | Exchange ticker or security ID for the stock under analysis |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `eps_growth_1yr` | decimal | EPS growth rate over the trailing 1 year (%) |
| `eps_growth_3yr` | decimal | EPS growth rate as a 3-year compound annual growth rate (%) |
| `eps_growth_5yr` | decimal | EPS growth rate as a 5-year compound annual growth rate (%) |
| `eps_growth_10yr` | decimal | EPS growth rate as a 10-year compound annual growth rate (%) |
| `eps_est_current_fy` | decimal | Consensus EPS estimate for the current fiscal year |
| `eps_est_next_fy` | decimal | Consensus EPS estimate for the next fiscal year |
| `eps_est_date_current_fy` | date | Date of the current fiscal year EPS consensus estimate |
| `lt_growth_estimate_mean_5yr` | decimal | Consensus long-term growth estimate, mean across contributing analysts, 5-year horizon (%) |
| `num_analyst_estimates` | integer | Number of analysts contributing to the consensus EPS estimate |
| `eps_actual_vs_expected_q1` | decimal | Actual EPS minus consensus estimate for the most recent completed quarter |
| `eps_actual_vs_expected_q2` | decimal | Actual EPS minus consensus estimate for the second most recent completed quarter |
| `eps_actual_vs_expected_q3` | decimal | Actual EPS minus consensus estimate for the third most recent completed quarter |
| `eps_actual_vs_expected_q4` | decimal | Actual EPS minus consensus estimate for the fourth most recent completed quarter |
| `revenue_growth_1yr` | decimal | Revenue growth rate over the trailing 1 year (%) |
| `fcf_growth_1yr` | decimal | Free cash flow growth rate over the trailing 1 year (%) |
| `fcf_growth_5yr` | decimal | Free cash flow growth rate as a 5-year compound annual growth rate (%) |
| `book_value_per_share_growth_1yr` | decimal | Book value per share growth rate over the trailing 1 year (%) |
| `div_growth_1yr` | decimal | Dividend per share growth rate over the trailing 1 year (%) — applicable to dividend-paying stocks only |
| `div_growth_5yr` | decimal | Dividend per share growth rate as a 5-year compound annual growth rate (%) — applicable to dividend-paying stocks only |

---

## Output / Derived Concepts

| Concept Name | Type | Description |
|---|---|---|
| `eps_growth_trajectory` | string | Historical EPS growth trajectory: Accelerating / Stable / Decelerating / Reversal |
| `implied_forward_growth` | decimal | Computed as (eps_est_next_fy − eps_est_current_fy) / abs(eps_est_current_fy) × 100 |
| `lt_estimate_vs_history_signal` | string | Whether consensus LT growth estimate is consistent with / optimistic vs. / conservative vs. 5yr historical CAGR |
| `earnings_surprise_pattern` | string | Derived pattern from last 4 quarters: Consistent Beats / Mixed / Consistent Misses / Sequential Deterioration |
| `revision_trend` | string | Direction of recent consensus estimate revisions: Rising / Stable / Falling — flag if unavailable |
| `growth_outlook_rating` | string | Overall growth verdict: Strong / Moderate / Slowing / Negative |
| `growth_narrative` | qualitative | 1–2 sentence summary of growth outlook with key flags |
