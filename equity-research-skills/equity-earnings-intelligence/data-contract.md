# Data Contract — Equity Earnings Intelligence

All concepts are provider-agnostic. Field IDs and tool names are defined in the relevant `providers/` adapter file.

| Concept Name | Type | Description |
|---|---|---|
| `eps_actual_q1` | numeric (USD) | Actual reported EPS for the most recent quarter (Q1 = most recent) |
| `eps_actual_q2` | numeric (USD) | Actual reported EPS for the second most recent quarter |
| `eps_actual_q3` | numeric (USD) | Actual reported EPS for the third most recent quarter |
| `eps_actual_q4` | numeric (USD) | Actual reported EPS for the fourth most recent quarter |
| `eps_expected_q1` | numeric (USD) | Consensus expected EPS for the most recent quarter at the time of reporting |
| `eps_expected_q2` | numeric (USD) | Consensus expected EPS for the second most recent quarter at the time of reporting |
| `eps_expected_q3` | numeric (USD) | Consensus expected EPS for the third most recent quarter at the time of reporting |
| `eps_expected_q4` | numeric (USD) | Consensus expected EPS for the fourth most recent quarter at the time of reporting |
| `eps_surprise_q1` | numeric (%) | EPS surprise percentage for the most recent quarter: (actual − expected) / |expected| × 100 |
| `eps_surprise_q2` | numeric (%) | EPS surprise percentage for the second most recent quarter |
| `eps_surprise_q3` | numeric (%) | EPS surprise percentage for the third most recent quarter |
| `eps_surprise_q4` | numeric (%) | EPS surprise percentage for the fourth most recent quarter |
| `eps_est_current_fy` | numeric (USD) (qualitative) | Current fiscal year EPS consensus estimate; derived from analyst research narrative as no direct structured field is available |
| `eps_est_next_fy` | numeric (USD) (qualitative) | Next fiscal year EPS consensus estimate; derived from analyst research narrative as no direct structured field is available |
| `eps_est_date_current_fy` | date | Date of the current fiscal year EPS estimate, used to assess estimate staleness |
| `num_analyst_estimates` | integer | Number of analysts contributing to the consensus EPS estimate; low values indicate thin coverage and elevated surprise risk |
| `lt_growth_estimate_mean_5yr` | numeric (%) | Mean long-term (5-year) EPS growth estimate from the analyst consensus |
| `post_earnings_analyst_narrative` | string (qualitative) | Analyst narrative published following the most recent earnings release; includes fair value revision direction, tone, and key takeaways |
| `earnings_quality_verdict` | string | Derived assessment of overall earnings quality pattern: Strong Beat Culture / In Line / Mixed / Miss Trend |
