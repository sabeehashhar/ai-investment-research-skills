# Target-Date Intelligence

## Purpose

Evaluates a target-date fund series across glide path design, underlying fund quality, and age-appropriate performance. Analyzes the full vintage series — not just a single fund — to assess whether the manager's approach to risk reduction over time is competitive and whether the building blocks are high quality.

---

## Step 1 — Series Identification and Vintage Enumeration

Identify the target-date series by name or a single vintage ticker. Resolve the full series: retrieve all vintages from the longest-horizon fund (e.g., 2065 or 2060) through the Income or Retirement Income fund. Each vintage is treated as a separate fund ID.

Confirm the series is a target-date strategy. If only a single fund is presented without series context, retrieve the most proximate vintage funds (five years earlier and five years later) to enable glide path comparison.

---

## Step 2 — Data Retrieval

For each vintage in the series, retrieve:

**Asset class exposures:**
- Equity allocation percentage
- Fixed income allocation percentage
- Cash allocation percentage

Retrieve at current date and at historical points to construct the glide path (10-, 20-, and 30-year-to-retirement markers where data is available).

**Underlying holdings and quality:**
- Underlying fund holdings list (fund names, weights) for each vintage
- Fund rating for each underlying fund
- Star rating for each underlying fund

**Performance:**
- Trailing 1-, 3-, and 5-year returns for each vintage
- Category peer returns for the matching target-date category (e.g., Target-Date 2030, Target-Date 2040) for each vintage

**Stress period performance:**
- 2022 return for each vintage (rate shock — near-retirement and income vintages with high bond duration were most exposed)
- 2020 return for each vintage (COVID drawdown and recovery — equity-heavy young vintages had deeper drawdowns)

**Qualitative research:**
- Glide path type classification: "to retirement" (equity glide path steepens to the retirement date, then flattens) vs. "through retirement" (equity continues declining for 10–20 years past retirement date)
- Manager philosophy on glide path design — how does equity-at-retirement compare to peers?

---

## Step 3 — Analysis

**Glide path construction:**
Plot the equity allocation at each vintage's current position relative to its target retirement date. Key reference points:
- 30 years to retirement: equity % for the 2055/2060 vintage
- 20 years to retirement: equity % for the 2045 vintage
- 10 years to retirement: equity % for the 2035 vintage
- At retirement: equity % for the 2025 vintage
- 10 years post-retirement: equity % for the Income vintage

**Glide path comparison:**
Compare each reference point to the category peer median equity allocation. Classify the series as:
- **Conservative**: equity-at-retirement below peer median by more than 5 percentage points
- **In-Line**: within 5 percentage points of peer median
- **Aggressive**: equity-at-retirement above peer median by more than 5 percentage points

**To/Through classification:**
- "To retirement" series: equity declines to a floor at the retirement date and stays there
- "Through retirement" series: equity continues declining for 10–20 years past retirement date

This distinction is material for income vintages — "through retirement" series are designed to support a multi-decade drawdown phase. Note which model is used and whether it aligns with the target investor's expected usage.

**Underlying fund quality:**
For each vintage, compute the weighted Fund rating distribution of underlying funds. Assess whether the building blocks are primarily Gold/Silver-rated. Flag any Negative-rated underlying fund.

**2022 stress performance (near-retirement focus):**
In 2022, interest rates rose sharply and both bonds and equities fell. Near-retirement vintages (2025, 2030) with above-average bond duration were hit particularly hard. Compare the 2025 and 2030 vintage returns to category peers in 2022. If a near-retirement vintage significantly underperformed peers in 2022, assess whether above-peer bond duration explains the gap.

---

## Step 4 — Output

Deliver the following:

1. **Glide path comparison table**: Equity allocation at 30/20/10 years to retirement, at-retirement, and post-retirement, vs. peer median at each point
2. **Glide path classification**: Conservative / In-Line / Aggressive; to-retirement vs. through-retirement type
3. **Underlying fund quality scorecard**: Aggregate Fund rating distribution by vintage; flag any Negative-rated underlying funds
4. **Key vintage performance comparison**: Trailing 1-, 3-, and 5-year returns for the 2025, 2030, 2035, 2045, and Income vintages vs. category peers
5. **2022 stress period spotlight**: Returns for near-retirement vintages (2025, 2030) vs. category peers; duration attribution if applicable
6. **Verdict**: One-sentence summary per vintage cluster — e.g., "Near-retirement vintages ran above-peer bond duration, which drove the series' worst-in-category 2022 performance, though longer-horizon vintages have been competitive."

---

## Step 5 — Guardrails

- Target-date analysis must always reference the specific retirement vintage. Never apply a series-level verdict to all vintages uniformly — the 2065 vintage and the Income vintage have fundamentally different risk profiles.
- Never give suitability advice about which vintage is appropriate for a specific investor. The right vintage depends on individual retirement timeline, risk tolerance, and income needs — all of which are outside this skill's scope.
- Glide path comparison to peers must use the correct vintage-matched category (e.g., do not compare the 2030 vintage to 2040-category peers).
- The 2022 rate shock analysis should be framed as a stress test and learning exercise, not as a criticism of any particular glide path philosophy — both aggressive and conservative approaches have justified rationales.
- If underlying fund data is unavailable for certain vintages (common for very long-horizon or Income vintages), note this explicitly rather than leaving gaps unexplained.
