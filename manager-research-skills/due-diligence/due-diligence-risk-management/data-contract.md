# Data Contract — Due Diligence Risk Management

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
| `nav_error_history` | list | Documented history of NAV calculation errors or restatements for this fund |
| `index_breach_history` | list | Documented history of index rule breaches or tracking failures requiring remediation |
| `corporate_action_error_flag` | boolean | Whether there are documented instances of mishandled corporate actions affecting portfolio accuracy |
| `regulatory_action_history` | list | Regulatory findings, censures, or fines related to fund operations |
| `compliance_function_note` | qualitative | Assessment of the provider's compliance department size, independence, and track record |
| `risk_governance_structure` | qualitative | Description of the firm's risk oversight: risk committee, independent risk function, escalation protocols |
| `third_party_fund_admin_flag` | boolean | Whether fund administration is outsourced to an independent third party |
| `custodian_name` | string | Name of the fund's custodian |
| `system_downtime_incidents` | list | Documented trading or operational system outages that affected the fund |
| `key_operational_staff_tenure` | qualitative | Tenure profile of key operational staff (fund accountants, compliance, operations leads) |
| `disaster_recovery_certification` | boolean | Whether the firm has a documented and tested BCP/DR plan |
| `analyst_research_narrative` | qualitative | Published qualitative commentary on operational quality, governance, or risk management culture |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `operational_risk_rating` | string | Overall rating: Strong / Adequate / Developing / Concerns Identified |
| `risk_management_narrative` | qualitative | 2–3 sentence summary of operational risk quality and specific governance gaps or strengths |
