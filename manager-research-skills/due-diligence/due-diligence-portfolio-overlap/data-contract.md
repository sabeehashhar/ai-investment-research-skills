# Data Contract — Due Diligence Portfolio Overlap

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the candidate ETF under evaluation |
| `existing_portfolio` | list | The investor's existing portfolio — either a list of fund tickers/IDs held, or a list of security positions with weights |

---

## Retrieved Concepts — Candidate Fund

| Concept Name | Type | Description |
|---|---|---|
| `candidate_holdings` | list | Full portfolio holdings for the candidate ETF: security identifiers and portfolio weights (%) |
| `candidate_top10_holdings` | list | Top 10 holdings by portfolio weight |
| `candidate_portfolio_date` | date | As-of date for the candidate ETF's holdings data |
| `candidate_number_of_holdings` | integer | Total number of distinct security positions in the candidate ETF |

---

## Retrieved Concepts — Existing Portfolio

| Concept Name | Type | Description |
|---|---|---|
| `existing_fund_holdings_{n}` | list | Full holdings for each fund in the existing portfolio; indexed by fund |
| `existing_fund_portfolio_date_{n}` | date | Holdings as-of date for each existing fund |
| `existing_portfolio_positions` | list | Aggregated security list with effective portfolio weights across all existing holdings |

---

## Computed Concepts

| Concept Name | Type | Description |
|---|---|---|
| `overlapping_securities` | list | Securities present in both the candidate ETF and the existing portfolio |
| `count_overlap` | integer | Number of securities in common between candidate and existing portfolio |
| `count_overlap_pct` | decimal | Overlap by count as a percentage of candidate ETF's total holdings |
| `candidate_weight_overlap` | decimal | Sum of candidate ETF weights for all overlapping securities (%) |
| `top10_overlap_positions` | list | Top 10 overlapping positions ranked by candidate ETF weight, with both ETF and portfolio weights |
| `concentration_flags` | list | Securities where combined weight would exceed 3% of total portfolio value |
| `sector_overlap_flags` | list | Sectors where adding the candidate ETF would increase combined exposure by >5 percentage points |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `overlap_verdict` | string | Portfolio overlap classification: Low / Moderate / High / Redundant |
| `overlap_narrative` | qualitative | 2–3 sentence explanation of the overlap verdict and key shared positions |
