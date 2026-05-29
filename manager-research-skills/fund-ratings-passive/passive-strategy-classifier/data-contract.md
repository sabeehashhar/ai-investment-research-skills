# Data Contract — Passive Strategy Classifier

This document defines every data concept required by the Passive Strategy Classifier skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| `factor_targets` | list of strings | List of factors the strategy explicitly targets (e.g., Value, Quality, Momentum) | Steps 2, 6 |
| `factor_definitions` | text (qualitative) | Description of how each targeted factor is measured and implemented by this strategy | Steps 2, 3 |
| `factor_academic_basis` | text (qualitative) | Academic literature support for each factor definition and the specific metrics used | Step 3 |
| `lookback_window` | string | Time period used to measure each factor signal (e.g., 12-minus-1-month for momentum) | Step 3 |
| `neutralisation_approach` | text (qualitative) | Whether and how the strategy neutralises sector, country, or market-cap biases in factor construction | Step 3 |
| `composite_method` | enum: Equal-Weight / Optimised / Sequential Screening / Single-Factor | Method used to combine multiple factor signals into a single portfolio construction decision | Step 3 |
| `weighting_scheme` | string | How securities are weighted once selected (e.g., factor-score weighted, equal-weighted, optimised) | Step 3 |
| `fund_size` | float (USD millions) | Total net assets of the fund, used for crowding and capacity assessment | Step 4 |
| `crowding_risk_flag` | boolean | Whether fund AUM exceeds 1% of the estimated factor-qualifying universe market cap, or crowding risk is flagged in analyst research | Step 4 |
| `strategy_complexity` | enum: Single-Factor / Multi-Factor Integrated / Multi-Factor Mixed / Alternative Risk Premia | Classification of the strategy's structural complexity | Step 5 |
| `style_box` | string | Style box position (size × value/growth), used to cross-check stated factor vs. actual portfolio tilt | Steps 2, 3 |
| `analyst_research_process` | text (qualitative) | Analyst research commentary on the investment process, factor model, and implementation approach | Steps 2, 3, 4 |
| `strategy_verdict` | enum: Well-Designed / Adequate / Concerns | Final verdict on factor strategy design quality | Step 6 |
