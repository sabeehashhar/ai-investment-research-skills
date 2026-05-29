# Data Contract — Securitized Strategy Intelligence

## Overview

This contract defines every data concept required by the `securitized-strategy-intelligence` skill. Concept names are abstract and provider-agnostic. Provider-specific mappings are maintained in `providers/`.

---

## Data Concepts

### Shared

| Concept | Type | Description |
|---|---|---|
| `fund_id` | string | Unique identifier for the fund |
| `category_name` | string | Fund category used to confirm strategy type |
| `trailing_return_1yr` | float | Fund trailing 1-year total return (%) |
| `trailing_return_3yr` | float | Fund trailing 3-year annualized total return (%) |
| `trailing_return_5yr` | float | Fund trailing 5-year annualized total return (%) |
| `rate_environment_returns` | list[{period_label, start_date, end_date, fund_return}] | Returns during rising and falling rate periods |
| `structural_complexity_verdict` | enum | Simple / Moderate / Complex (derived) |

### Securitized Credit Branch

| Concept | Type | Description |
|---|---|---|
| `agency_mbs_pct` | float | Percentage of portfolio in agency MBS (FNMA, FHLMC, GNMA) |
| `non_agency_mbs_pct` | float | Percentage of portfolio in non-agency (private label) MBS |
| `cmo_pct` | float | Percentage of portfolio in CMO tranches (approximation) |
| `abs_pct` | float | Percentage of portfolio in asset-backed securities |
| `cmbs_pct` | float | Percentage of portfolio in commercial MBS |
| `cmo_structure_breakdown` | string | Qualitative description of CMO tranche composition: senior, mezzanine, Z-tranche, IO strip exposures |
| `prepayment_risk_narrative` | string | Analyst description of prepayment positioning and behavior in falling rate environments |

### Bank Loan Branch

| Concept | Type | Description |
|---|---|---|
| `bank_loan_pct` | float | Percentage of portfolio in bank loans |
| `credit_line_available` | string | Qualitative description of revolving credit facility availability and size |
| `liquidity_management_approach` | string | Analyst description of how the manager handles settlement lag and redemption pressure |
| `beyond_loans_diversification` | string | Qualitative description of non-loan holdings (HY bonds, CLOs, etc.) |
