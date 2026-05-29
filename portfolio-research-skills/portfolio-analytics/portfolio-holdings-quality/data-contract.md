# Data Contract: portfolio-holdings-quality

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tickers` | `list[str]` | Yes | — | List of portfolio holding tickers |
| `weights` | `list[float]` | Yes | — | Portfolio weights; must sum to 1.0 (±0.001 tolerance) |

---

## Intermediate Data (from Morningstar MCP — not passed via script)

The agent fetches the following per-holding data directly via Morningstar MCP tool calls before invoking the aggregation script. Field IDs are in `_providers-internal/morningstar/portfolio-holdings-quality.md`.

| Concept | Semantic Name | Type | Source |
|---------|--------------|------|--------|
| Economic moat rating | `moat_rating` | `str`: `"Wide"`, `"Narrow"`, `"None"`, `null` | Morningstar Direct |
| Morningstar star rating | `star_rating` | `int` 1–5 or `null` | Morningstar Direct |
| Price-to-fair-value | `price_to_fv` | `float` or `null` | Morningstar Direct |
| ESG risk score (Sustainalytics) | `esg_risk_score` | `float` or `null` | Morningstar Direct |
| ESG risk category | `esg_risk_category` | `str`: `"Negligible"`, `"Low"`, `"Medium"`, `"High"`, `"Severe"`, `null` | Morningstar Direct |
| Analyst coverage flag | `has_coverage` | `bool` | Morningstar Direct |

---

## Script Input (--data argument)

The `run_portfolio_holdings_quality.py` script accepts pre-fetched data as a JSON array via `--data`:

```json
[
  {
    "ticker": "AAPL",
    "weight": 0.4,
    "moat_rating": "Wide",
    "star_rating": 4,
    "price_to_fv": 0.92,
    "esg_risk_score": 16.3,
    "esg_risk_category": "Low",
    "has_coverage": true
  },
  {
    "ticker": "BND",
    "weight": 0.2,
    "moat_rating": null,
    "star_rating": null,
    "price_to_fv": null,
    "esg_risk_score": null,
    "esg_risk_category": null,
    "has_coverage": false
  }
]
```

---

## Outputs

```json
{
  "holdings_quality": [
    {
      "ticker": "AAPL",
      "weight": 0.4,
      "moat_rating": "Wide",
      "star_rating": 4,
      "price_to_fv": 0.92,
      "esg_risk_score": 16.3,
      "esg_risk_category": "Low",
      "has_coverage": true,
      "valuation_component": 20,
      "star_component": 24,
      "moat_component": 40,
      "holding_quality_score": 84
    }
  ],
  "aggregate_moat_distribution": {
    "wide_pct": 0.6234,
    "narrow_pct": 0.2541,
    "none_pct": 0.1225
  },
  "weighted_avg_pfv": 0.9823,
  "weighted_avg_star_rating": 3.8,
  "weighted_avg_esg_risk_score": 18.4,
  "quality_score": 72.3,
  "low_coverage_warning": false,
  "coverage_pct": 0.8,
  "covered_weight": 0.8,
  "uncovered_tickers": ["BND"],
  "total_tickers": 5,
  "covered_tickers": 4
}
```

### Output Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `holdings_quality` | `list[dict]` | Per-holding quality data with individual component scores |
| `holdings_quality[].holding_quality_score` | `float` | Composite quality score for this holding (0–100) |
| `aggregate_moat_distribution` | `dict` | Portfolio weight distribution across moat categories (coverage-adjusted) |
| `aggregate_moat_distribution.wide_pct` | `float` | Fraction of covered weight in Wide moat holdings |
| `aggregate_moat_distribution.narrow_pct` | `float` | Fraction of covered weight in Narrow moat holdings |
| `aggregate_moat_distribution.none_pct` | `float` | Fraction of covered weight in No moat holdings |
| `weighted_avg_pfv` | `float` | Weighted average price-to-fair-value across covered holdings (null if no P/FV data) |
| `weighted_avg_star_rating` | `float` | Weighted average star rating across covered holdings (null if no star data) |
| `weighted_avg_esg_risk_score` | `float` | Weighted average ESG risk score across holdings with ESG data (null if unavailable) |
| `quality_score` | `float` | Portfolio composite quality score (0–100); see SKILL.md for formula |
| `low_coverage_warning` | `bool` | True if analyst coverage < 50% of portfolio weight |
| `coverage_pct` | `float` | Fraction of portfolio weight with analyst coverage |
| `covered_weight` | `float` | Sum of weights for covered holdings |
| `uncovered_tickers` | `list[str]` | Tickers with no analyst coverage |

---

## Quality Score Formula

```
moat_component    = weighted_avg(moat_score)    × 40     # Wide=1.0, Narrow=0.5, None=0.0
valuation_component = weighted_avg(val_score)   × 30     # P/FV<0.85→1.0, 0.85-1.0→0.67, 1.0-1.15→0.33, >1.15→0.0
star_component    = (weighted_avg_star / 5)     × 30

quality_score = moat_component + valuation_component + star_component
```

Score interpretation: 0–30 = Low Quality, 30–55 = Below Average, 55–70 = Average, 70–85 = Above Average, 85–100 = High Quality.
