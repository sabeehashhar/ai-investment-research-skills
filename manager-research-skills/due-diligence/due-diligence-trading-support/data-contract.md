# Data Contract — Due Diligence Trading Support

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
| `replication_method` | string | Fund replication approach: Full Physical / Sampling / Synthetic (swap-based) |
| `creation_unit_size` | decimal | Minimum basket size for AP creation/redemption transactions (USD equivalent) |
| `in_kind_creation_flag` | boolean | Whether the fund supports in-kind creation/redemption |
| `cash_creation_flag` | boolean | Whether cash creations are required (vs. in-kind) |
| `authorized_participant_count` | integer | Number of APs with active creation/redemption agreements |
| `authorized_participant_names` | list | Names of authorized participants with active agreements |
| `ap_concentration_flag` | boolean | Whether creation/redemption activity is concentrated in fewer than 3 APs |
| `premium_discount_avg_1yr` | decimal | Average daily premium/discount to NAV over trailing 12 months (%) |
| `premium_discount_max_1yr` | decimal | Maximum single-day premium or discount over trailing 12 months (%) |
| `days_premium_discount_gt1pct` | integer | Number of days in the past year where premium/discount exceeded 1% in either direction |
| `provider_capital_commitment_flag` | boolean | Whether the provider offers capital commitment for large institutional orders |
| `provider_custom_basket_flag` | boolean | Whether the provider supports custom basket creation/redemption |
| `provider_trading_desk_quality` | qualitative | Assessment of ETF provider trading desk responsiveness and institutional service quality |
| `analyst_research_narrative` | qualitative | Published research commentary on provider trading quality or AP relationships |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `trading_support_rating` | string | Overall rating: Strong / Adequate / Developing / Concerns Identified |
| `trading_support_narrative` | qualitative | 2–3 sentence summary of trading support quality and key risk factors |
