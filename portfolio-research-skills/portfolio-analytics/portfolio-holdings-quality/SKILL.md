# Skill: portfolio-holdings-quality

## Purpose
Apply a Morningstar quality overlay to a portfolio's holdings. For each holding, retrieve moat rating, star rating, price-to-fair-value, and ESG risk score from Morningstar Direct. Aggregate into a portfolio-level quality profile: moat distribution, weighted average P/FV, weighted average star rating, and overall quality score.

> **Note**: This skill requires Morningstar Direct access via MCP tools. For field ID mappings and MCP tool names, see `_providers-internal/morningstar/portfolio-holdings-quality.md` (gitignored; not included in this repository).

---

## Inputs
See `data-contract.md` for full schema. Key inputs:
- `tickers` — list of portfolio holding tickers
- `weights` — list of corresponding weights (sum to 1.0)

---

## Workflow

### Step 1: Validate Inputs
- Confirm weights sum to 1.0 (±0.001 tolerance).
- Confirm `len(tickers) == len(weights)`.

### Step 2: Resolve Morningstar IDs
For each ticker in the portfolio:
- Use the Morningstar MCP ID lookup tool to resolve the exchange ticker to a Morningstar security ID.
- Record which tickers have Morningstar analyst coverage and which do not.
- Tickers without analyst coverage will have `null` quality fields in the output.

### Step 3: Fetch Quality Data Fields
For each ticker with a Morningstar ID, fetch the following fields using the Morningstar MCP data tool (field IDs are in `_providers-internal/morningstar/portfolio-holdings-quality.md`):
- **Moat rating** — Economic moat (Wide / Narrow / None)
- **Star rating** — Morningstar star rating (1–5)
- **Price-to-fair-value** — Current price as a fraction of analyst fair value estimate
- **ESG risk score** — Sustainalytics ESG risk score (numeric, lower = less risk)
- **ESG risk category** — Negligible / Low / Medium / High / Severe

Fetch these fields in batch where possible. Handle rate limits gracefully.

### Step 4: Aggregate Portfolio-Level Metrics

**Moat distribution** (weighted by portfolio weight, coverage-adjusted):
- `wide_pct` = sum of weights where moat = "Wide" / sum of weights with coverage
- `narrow_pct` = sum of weights where moat = "Narrow" / sum of weights with coverage
- `none_pct` = sum of weights where moat = "None" / sum of weights with coverage

**Weighted average price-to-fair-value**:
- `weighted_avg_pfv` = sum(weight_i × P/FV_i) / sum(weight_i for tickers with P/FV data)

**Weighted average star rating**:
- `weighted_avg_star_rating` = sum(weight_i × stars_i) / sum(weight_i for tickers with star rating)

**Coverage percentage**:
- `coverage_pct` = sum of weights for tickers with analyst coverage / total portfolio weight

**Quality score (0–100)**:
Compute a composite quality score using the following heuristic:
- Moat component (40 pts): Wide = 40/holding, Narrow = 20/holding, None = 0/holding (weighted average)
- Valuation component (30 pts): P/FV < 0.85 → 30 pts; 0.85–1.0 → 20 pts; 1.0–1.15 → 10 pts; > 1.15 → 0 pts (weighted average)
- Star rating component (30 pts): stars × 6 (so 5-star = 30 pts, 4-star = 24 pts, etc.) (weighted average)
- Final score = moat_component + valuation_component + star_component
- Report as 0–100. If coverage < 50%, add a `"low_coverage_warning": true` flag.

### Step 5: Run the Aggregation Script
Pass the pre-fetched Morningstar data (as a JSON string) to `scripts/run_portfolio_holdings_quality.py` via the `--data` argument to compute all aggregate metrics:

```
python scripts/run_portfolio_holdings_quality.py \
  --data '[{"ticker": "AAPL", "weight": 0.4, "moat_rating": "Wide", ...}]'
```

### Step 6: Build the Visualisations

**Moat distribution donut chart**:
- Three-segment donut: Wide (green), Narrow (yellow), None (red)
- Label each segment with the percentage
- Title: "Portfolio Moat Distribution (% of covered assets)"

**P/FV vs Star Rating scatter chart**:
- X-axis: Price-to-Fair-Value (each holding as a point)
- Y-axis: Star Rating (1–5)
- Size the points by portfolio weight
- Colour by moat: Wide = green, Narrow = yellow, None = red
- Add vertical reference line at P/FV = 1.0 (fair value)
- Add horizontal reference line at star = 3.0 (neutral)
- Label points with ticker symbols

### Step 7: Format the Holdings Quality Table

| Ticker | Weight | Moat | Stars | P/FV | ESG Risk | ESG Category |
|--------|--------|------|-------|------|----------|--------------|

Sort by weight descending. Mark uncovered tickers with "N/A" and a note.

### Step 8: Write the Narrative
Write 3–4 sentences covering:
1. Overall moat quality of the portfolio (e.g., "X% of the portfolio by weight holds Wide moat companies")
2. Valuation context (weighted average P/FV vs 1.0; overvalued/fairly valued/undervalued)
3. Star rating interpretation (weighted average stars; directional view)
4. ESG risk profile and any concentration in high-risk names

---

## Output
- JSON data (from script + MCP tool calls)
- Moat distribution donut chart
- P/FV vs Star Rating scatter chart (sized by weight)
- Holdings quality table
- 3–4 sentence narrative

---

## Error Handling
- If Morningstar Direct is unavailable, output the table with all quality fields as `null` and note that MCP access is required.
- If a ticker is not found in Morningstar's universe (e.g., a non-covered ETF), mark as `"no_coverage"`.
- If coverage falls below 50% of the portfolio by weight, display a prominent warning that aggregate metrics may not be representative.
