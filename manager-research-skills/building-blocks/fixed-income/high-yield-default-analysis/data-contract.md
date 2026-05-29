# Data Contract — High Yield Default Analysis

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
| `defaulted_securities_pct` | decimal | Percentage of portfolio in securities rated D or in default/distressed status (%) |
| `defaulted_securities_list` | list | List of defaulted/distressed holdings: security name, position size, entry/exit dates |
| `distressed_securities_pct` | decimal | Percentage of portfolio in securities with credit spreads >1000bps but not yet technically defaulted (%) |
| `fallen_angel_exposure_pct` | decimal | Percentage of portfolio in recently downgraded former investment-grade securities now rated high yield (%) |
| `default_contribution_to_return` | decimal | Estimated return contribution from defaulted/distressed positions over trailing 3 years (%) |
| `avg_recovery_rate` | decimal | Average recovery rate achieved on positions exited through default/restructuring (cents per dollar) |
| `time_to_exit_defaulted_positions` | decimal | Average time from default event to portfolio exit (months) |
| `write_down_history` | list | Documented instances of material write-downs or fair value marks on defaulted holdings |
| `credit_quality_distribution` | object | Full credit quality breakdown: AAA through D and NR, as percentage of portfolio |
| `ccc_and_below_pct` | decimal | Percentage of portfolio rated CCC or below (%) |
| `yield_to_worst` | decimal | Fund yield to worst (%) |
| `spread_duration` | decimal | Portfolio spread duration (years) — sensitivity to credit spread changes |
| `benchmark_default_rate` | decimal | Trailing 12-month default rate for the fund's benchmark or peer category (%) |
| `benchmark_ccc_pct` | decimal | CCC-and-below percentage for the fund's benchmark index (%) |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `default_risk_rating` | string | Default risk classification: Low / Moderate / Elevated / High |
| `default_analysis_narrative` | qualitative | 3–4 sentence assessment of default exposure, recovery experience, and portfolio quality signals |
