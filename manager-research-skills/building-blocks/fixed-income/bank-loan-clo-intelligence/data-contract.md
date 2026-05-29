# Data Contract — Bank Loan & CLO Intelligence

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the fund under analysis |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `bank_loan_pct` | decimal | Percentage of portfolio in floating-rate bank loans / leveraged loans (%) |
| `clo_pct` | decimal | Percentage of portfolio in CLO tranches, all ratings combined (%) |
| `clo_tranche_distribution` | object | Breakdown of CLO exposure by tranche rating: AAA, AA, A, BBB, BB, equity (% each) |
| `loan_average_credit_quality` | string | Average credit quality of the loan book (e.g., B+, B, B-) |
| `loan_industry_concentration` | list | Top 5 industries by loan portfolio weight with percentage |
| `loan_issuer_concentration` | list | Top 10 individual loan issuers by portfolio weight with percentage |
| `secured_vs_unsecured_loan_split` | object | Percentage of bank loans in first-lien senior secured vs. second-lien or unsecured |
| `fund_size_monthly` | decimal | Fund AUM in USD millions (most recent month-end) |
| `liquid_assets_pct` | decimal | Percentage of portfolio in liquid publicly-traded assets (cash, Treasuries, IG bonds) |
| `lines_of_credit` | object | Whether the fund has a committed credit facility; notional amount and key terms |
| `redemption_gates_flag` | boolean | Whether the fund has redemption gate provisions in its prospectus |
| `notice_period_days` | integer | Redemption notice period required by the fund (days); null if not required |
| `loan_settlement_days` | integer | Typical settlement period for bank loan transactions (business days) |
| `fund_duration` | decimal | Portfolio effective duration (years) |
| `yield_to_maturity` | decimal | Fund yield to maturity or yield to worst (%) |
| `beta_vs_credit_index` | decimal | Portfolio beta vs. a leveraged loan or high-yield credit index |
| `max_drawdown_3yr` | decimal | Maximum drawdown over the trailing 3 years (%) |
| `drawdown_recovery_days` | integer | Calendar days to recover from the maximum 3-year drawdown event |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `liquidity_risk_rating` | string | Liquidity risk classification: Low / Moderate / Elevated / High |
| `credit_risk_rating` | string | Credit risk classification: Investment Grade / Cross-Over / High Yield / Distressed |
| `bank_loan_clo_narrative` | qualitative | 3–4 sentence assessment of exposure quality, liquidity management, and primary risks |
