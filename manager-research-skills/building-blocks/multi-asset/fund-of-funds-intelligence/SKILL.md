# Fund of Funds Intelligence

## Purpose

Evaluates fund-of-funds (FoF) structures by analyzing the quality of underlying fund holdings, tracking changes in allocation across time periods, and assessing the total cost of ownership including fee layering. Delivers an aggregate quality scorecard and identifies any material concerns in the underlying fund lineup.

---

## Step 1 — Fund Identification and Structure Confirmation

Identify the fund by name or ticker and resolve it to a unique security ID. Confirm the fund is a fund-of-funds structure — it holds shares of other funds, not direct securities. If the fund holds both underlying funds and direct securities (a common variation), note the split and proceed, applying this skill's framework to the underlying fund portion.

---

## Step 2 — Data Retrieval

**Current underlying holdings:**
Retrieve the current list of all underlying fund holdings: fund names, tickers or identifiers, and weights as a percentage of the total FoF portfolio.

**Quality ratings for each underlying fund:**
For each underlying fund in the portfolio, retrieve:
- Fund rating (Gold, Silver, Bronze, Neutral, Negative)
- Star rating (1–5 stars)
- Trailing 3-year return

**Portfolio snapshots for change analysis:**
Retrieve two holdings snapshots at different points in time:
- Current date holdings
- Holdings approximately 1–2 years ago

This enables identification of underlying funds added, removed, or significantly reweighted between the two dates.

**Cost structure:**
- FoF-level expense ratio
- Expense ratios for each underlying fund

---

## Step 3 — Analysis

**Aggregate quality assessment:**
Compute the weighted Fund rating distribution across all underlying funds, using portfolio weight as the aggregation weight:
- % of assets in Gold-rated underlying funds
- % of assets in Silver-rated underlying funds
- % of assets in Bronze-rated underlying funds
- % of assets in Neutral-rated underlying funds
- % of assets in Negative-rated underlying funds

Rate the aggregate quality: Excellent (>70% in Gold/Silver), Good (50–70% in Gold/Silver), Mixed (30–50% in Gold/Silver), Concerning (<30% in Gold/Silver or any Negative-rated holding).

**Negative Fund rating flag:**
Flag any underlying fund with a Negative Fund rating as a material concern. A Negative rating indicates the fund is expected to underperform its category index after fees — holding it in a FoF structure adds a fee layer on top of an already expected underperformer.

**Portfolio evolution — added and removed holdings:**
Compare the two snapshots. Identify:
- Funds added since the prior snapshot (new positions) and their Fund ratings
- Funds removed since the prior snapshot (exits) and their last-known Fund ratings
- Funds with weighting changes greater than 5 percentage points

**Fee layering analysis:**
Total cost stack = FoF expense ratio + weighted average of underlying fund expense ratios.

Compute: total_cost = fof_expense_ratio + sum(underlying_weight × underlying_expense_ratio).

Compare the total cost stack to the FoF's category peer expense ratio. Flag if total cost is more than 50bps above the category median.

**Concentration:**
Flag any single underlying fund with allocation greater than 20% of the FoF portfolio. Assess whether this concentrated position dominates the FoF's risk and return profile.

**Diversification quality:**
Assess whether underlying funds are truly diversified. If the top-5 underlying funds share the same category or style, the FoF may offer less diversification than it appears. Note correlation risk where underlying funds have similar exposures.

---

## Step 4 — Output

Deliver the following:

1. **Underlying fund quality scorecard**: Table of all underlying funds with weight, Fund rating, star rating, and 3-year return
2. **Aggregate Fund rating distribution**: % of assets in each Fund rating tier; aggregate quality verdict
3. **Portfolio change table**: Funds added, removed, and significantly reweighted between the two snapshots
4. **Fee stack summary**: FoF expense ratio, weighted underlying expense ratio, total cost stack, vs. category peer median
5. **Material concerns**: Explicit list of any Negative-rated underlying funds, concentration flags, or diversification concerns
6. **Aggregate quality verdict**: One-sentence summary — e.g., "The FoF holds primarily Gold/Silver-rated underlying funds, but fee layering results in a total cost stack 80bps above the category median, materially eroding the quality advantage."

---

## Step 5 — Guardrails

- Assess underlying fund quality using provider ratings, not personal judgment. The Fund rating framework is the reference standard for this skill.
- Any underlying fund with a Negative Fund rating must be flagged explicitly — this is a material concern and should appear prominently in the output.
- Fee layering analysis is mathematical and objective; never soften cost concerns — present the total cost stack factually.
- Correlation among underlying funds requires judgment. If the data does not support a rigorous correlation analysis, describe the overlap qualitatively (e.g., "three of the five largest positions are large-cap US equity growth funds").
- Portfolio evolution analysis depends on the quality and comparability of two holdings snapshots. If holding dates differ by more than 3 months from the intended comparison points, note this as a limitation.
