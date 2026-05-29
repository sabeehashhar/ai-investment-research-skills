# Fund Rating Assembler

## Purpose

Synthesis skill that assembles individual pillar assessments into a complete, committee-ready Fund Rating brief. This is the output layer of the manager research workflow — it takes the results of five pillar sub-skills, applies the Fund Rating logic, and produces a structured analytical brief ready for investment committee review.

---

## Step 1 — Fund Identification and Pillar Input Check

Identify the fund by name or ticker.

Check whether any of the five pillar analyses are already available in the current conversation context:
- **Investment Team pillar** — from `investment-team-intelligence`
- **Process pillar** (Portfolio Construction) — from `portfolio-construction-intelligence`
- **Performance pillar** — from `performance-attribution-intelligence`
- **Price pillar** (Operations and Fees) — from `operations-and-flows-intelligence`
- **Firm pillar** — from `firm-intelligence`

If any pillar analysis is missing from context, run the corresponding sub-skill before proceeding. Run all missing sub-skills before moving to Step 2. Do not proceed to assembly with incomplete pillar inputs — partial assembly produces an unreliable brief.

---

## Step 2 — Pillar Verdict Assembly

Extract the verdict and key evidence from each pillar sub-skill output. Standardize each verdict to one of the following labels:

**People:**
- Strong | Adequate | Weak

**Process (Portfolio Construction):**
- High-Conviction | Moderate | Closet-Index

**Performance:**
- Consistent Outperformer | Inconsistent | Underperformer

**Price (Operations/Fees):**
- Competitive | In-Line | Expensive

**Parent:**
- Strong Steward | Adequate | Concerns Identified

For each pillar, record:
- The verdict label
- 2–3 sentences of supporting evidence from the sub-skill output
- The data as-of date used in that pillar's analysis
- Any flags raised (e.g., short track record, incomplete data, manager transition pending)

---

## Step 3 — Fund Rating Logic

Apply the following decision framework to derive a suggested Fund rating:

**Gold:**
- Strong in at least 3 pillars, including both People and Process
- No Weak, Closet-Index, or Concerns Identified verdicts in any pillar
- Performance is Consistent Outperformer or at minimum Inconsistent with a positive long-term trend
- Price is Competitive or In-Line

**Silver:**
- Strong in at least 2 pillars (People and/or Process required)
- Remaining pillars are Adequate, In-Line, or Moderate
- No critical failures (no Weak in People, no Concerns Identified in Parent, no persistent Underperformer in Performance)

**Bronze:**
- Adequate across most pillars; one potential weakness that is not disqualifying
- People and Process are at least Moderate/Adequate
- Performance may be Inconsistent but not a persistent Underperformer
- Price may be In-Line or slightly Expensive

**Neutral:**
- Mixed picture: some strengths in isolated pillars, counterbalanced by weaknesses elsewhere
- No compelling case for Fund rating status but no critical failures either

**Negative:**
- Weak or Concerns Identified in 2 or more pillars
- OR persistent Underperformer in Performance combined with Weak in People or Process
- OR Closet-Index Process combined with Expensive Price (active risk not justified by fee or differentiation)

**Confidence level:**
Assign one of three confidence levels based on data completeness:
- **High**: All five pillars have complete, up-to-date data; full manager tenure available; no data gaps flagged
- **Medium**: 4 of 5 pillars complete; minor data gaps noted; tenure ≥ 3 years
- **Low**: 3 or fewer pillars complete; significant data gaps; tenure < 3 years; or material uncertainty in one or more verdicts

---

## Step 4 — Final Brief Composition

Compose the final analytical brief with the following sections:

1. **Executive summary** — 2–3 sentences covering the fund's overall investment case, the suggested rating, and the primary rationale.

2. **Pillar-by-pillar summary table** — columns: Pillar | Verdict | Key Evidence (1 sentence) | Data As-Of.

3. **Suggested Fund rating** — state the suggested rating explicitly, followed by a paragraph explaining which pillars drove the rating and what would cause it to be revised upward or downward.

4. **Key monitoring flags** — a bulleted list of items that, if they changed, would trigger a reassessment: e.g., manager departure, expense ratio increase, AUM growth concerns, parent organization changes.

5. **Confidence statement** — note the confidence level (High/Medium/Low), list any data gaps, and identify which pillars have the most uncertainty.

6. **Data as-of dates** — a table listing the as-of date for each data input, making clear when the analysis was conducted and when inputs should be refreshed.

---

## Step 5 — Guardrails

- **This skill produces a SUGGESTED rating for analytical review only.** It is not an official Fund Rating. Label all output as **"Analyst Research Brief — Not an Official Rating"** in a visible header.
- The official Fund Rating (if available from the connected data provider) can be retrieved for cross-validation — if the suggested rating differs significantly from the official rating, note the discrepancy and explain what drives the difference.
- Do not publish or distribute the suggested rating as if it were an official rating. Its purpose is to support an analyst's internal review process.
- If fewer than 3 pillars have complete data, do not issue a suggested rating. Instead, produce a **partial brief** listing the available pillar assessments and explicitly stating that a rating cannot be responsibly suggested until the remaining pillars are analyzed.
- Always include the confidence level. A High confidence brief with a Bronze rating is more actionable than a Low confidence brief with a Gold rating.
