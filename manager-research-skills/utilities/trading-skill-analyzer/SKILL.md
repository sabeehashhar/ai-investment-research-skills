# Trading Skill Analyzer

## Purpose

Evaluates whether the portfolio manager's active trading decisions added or destroyed value compared to a simulated buy-and-hold version of the same strategy. Separates the contribution of stock selection, sector allocation, and trade timing — answering whether the manager's activity justified its cost.

---

## Step 1 — Fund and Tenure Identification

Identify the fund by name or ticker. Retrieve the current manager's start date to define the evaluation period. The analysis should cover the manager's full tenure where data is available; if tenure exceeds 10 years, focus on the most recent 5 years for the primary analysis and provide a 10-year summary.

---

## Step 2 — Data Retrieval

Retrieve the following:

- **Actual fund returns** over the manager's tenure period (annualized)
- **Benchmark returns** over the same period
- **Turnover ratio**: annual portfolio turnover as a percentage; retrieve the most recent value and a 5-year average if available
- **Attribution decomposition** for the manager's tenure (or the longest available period):
  - **Stock selection effect**: contribution to active return from individual security selection, holding sector weights constant
  - **Sector allocation effect**: contribution to active return from overweighting/underweighting sectors relative to the benchmark
  - **Interaction effect**: the joint contribution of allocation and selection decisions — a positive interaction effect indicates the manager tended to overweight sectors where their security picks also outperformed (a sign of good timing and conviction)
- **Trading philosophy narrative** from analyst research: does the analyst describe the manager as a high-conviction buy-and-hold investor, an active trader, or something in between?

---

## Step 3 — Three-Question Analysis

The attribution decomposition is used to answer three distinct questions about where (and whether) the manager added value:

**Question 1 — Did trading add value?**
Examine the **interaction effect**. A positive interaction effect suggests the manager's buy and sell timing was constructive — they tended to hold the right securities at the right times. A negative interaction effect suggests that trading activity detracted from returns that might have been earned by simply holding positions.
- Cross-reference with turnover ratio: high turnover + negative interaction = strong signal that trading destroyed value
- High turnover + positive interaction = trading was productive but expensive; net assessment depends on magnitude

**Question 2 — Did sector allocation add value?**
Examine the **sector allocation effect**. Positive allocation effect = the manager added value by overweighting outperforming sectors and underweighting underperforming ones. This reflects top-down judgment about sector positioning.
- Note: for bottom-up stock-pickers, allocation effect is often incidental rather than intentional; flag this if the analyst research describes a pure stock-picker approach

**Question 3 — Did stock selection add value?**
Examine the **stock selection effect**. This is the most direct measure of the manager's individual security picking skill, isolated from timing and allocation decisions.
- The selection effect is the most reliable signal for fundamental active managers
- Compare selection effect over multiple periods (1yr, 3yr, 5yr) to assess consistency

---

## Step 4 — Output

Produce the following:

1. **Attribution decomposition table** — columns: Period | Selection Effect | Allocation Effect | Interaction Effect | Total Active Return. Rows: trailing 1yr, 3yr, 5yr (or available periods).
2. **Narrative interpretation** — 2–3 sentences per component explaining what the numbers mean in the context of this fund and manager style.
3. **Trading skill verdict** — one of three designations:
   - **Skilled Trader**: positive interaction effect across multiple periods; high turnover justified by active return contribution
   - **Neutral**: interaction effect near zero; trading neither added nor subtracted material value
   - **Trading Detracted Value**: persistently negative interaction effect; turnover costs likely not offset by timing benefits
4. **Overall active return decomposition summary** — how much of the fund's total active return came from selection vs. allocation vs. interaction, expressed as percentages of the total.

---

## Step 5 — Guardrails

- **Attribution methodology must be disclosed.** This skill uses the Brinson-Hood-Beebower (BHB) attribution framework. Always state this in the output. Different attribution methodologies will produce different component values.
- The **interaction effect is an imperfect proxy for timing skill** — it captures the joint effect of allocation and selection decisions but cannot perfectly isolate pure timing. Note this limitation explicitly.
- For periods shorter than 3 years, attribution figures are **statistically unreliable** — flag this clearly and treat the verdict as provisional.
- Do not conflate high turnover with poor skill or low turnover with good skill — these are separate dimensions. High-turnover funds with positive interaction effects are trading effectively; the question is whether net active return justifies the associated costs.
- Attribution data may not be available for all funds or periods. If not available, note the gap and rely on turnover ratio + return series as a proxy analysis.
