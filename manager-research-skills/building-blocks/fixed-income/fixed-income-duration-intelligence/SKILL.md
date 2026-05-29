# Fixed Income Duration Intelligence

## Purpose

Evaluates a fixed income fund's duration positioning relative to category peers and explains how that positioning has shaped historical performance — especially across key rate-shock and flight-to-quality periods.

---

## Step 1 — Fund Identification and Category Confirmation

Identify the fund by name or ticker and resolve it to a unique security ID. Confirm the fund is a fixed income strategy. If the fund is equity-focused or multi-asset, redirect to the appropriate skill. Retrieve the fund's category name to establish the peer universe for duration comparison.

---

## Step 2 — Data Retrieval

Retrieve the following data points:

**Duration:**
- Current fund duration
- Category peer median duration (screener-derived)
- Duration time series to assess drift over the manager's tenure

**Performance:**
- Trailing 1-, 3-, and 5-year returns with category percentile ranks
- Returns during key macro stress periods using custom date ranges:
  - **2022 rate shock** (Jan 2022 – Dec 2022): rising rate environment, long-duration funds punished
  - **2020 flight-to-quality rally** (Mar 2020 – Dec 2020): falling rates, long-duration funds rewarded
  - **2013 taper tantrum** (May 2013 – Dec 2013): include only if within manager tenure

**Manager context:**
- Manager start date as the time anchor for all historical comparisons
- Limit historical analysis to the current manager's tenure; note explicitly if data extends prior to tenure

---

## Step 3 — Analysis

**Duration stance:**
Compare fund duration to category peer median. Classify as Short (more than 0.5 years below median), In-Line (within 0.5 years), or Long (more than 0.5 years above median).

**Performance attribution via duration:**
Cross-reference duration positioning with return outcomes across the identified stress periods. If the fund outperformed peers in 2022, assess whether short duration positioning explains the outperformance. If the fund underperformed in 2020, assess whether below-median duration explains the shortfall. Note when attribution is directionally consistent vs. when other factors likely dominated.

**Duration drift:**
Assess whether the manager has meaningfully changed duration over time. Flag any shift greater than 1 year in effective duration as a significant tactical or structural change. Identify the approximate timing and consider whether macro context (rate cycle phase) explains the shift.

**Rate sensitivity implication:**
Longer duration increases price sensitivity to interest rate changes (approximately 1% rate increase = duration % price decline). Quantify this explicitly: if fund duration is 7 years and category median is 5 years, the fund has approximately 2% more downside per 100bps rate rise. Frame this as a risk disclosure, not a negative judgment.

---

## Step 4 — Output

Deliver the following:

1. **Duration comparison table**: Fund duration vs. category median, difference, and directional stance verdict (Short / In-Line / Long)
2. **Stress period performance table**: Fund return, category return, and rank for each stress period
3. **Duration drift narrative**: Key changes in duration over time with timing and rationale
4. **Performance attribution narrative**: Clear explanation linking duration stance to realized performance across key periods
5. **Duration verdict**: One-sentence summary — e.g., "The fund has consistently run short duration vs. peers, which has been a performance tailwind in rising rate environments but a headwind during 2020's rally."

---

## Step 5 — Guardrails

- Duration is a tool, not a judgment. A short-duration fund is not inherently better or worse than a long-duration fund — the appropriateness depends on the investor's rate view and time horizon.
- Always pair duration analysis with realized performance. Never imply a duration stance was correct or incorrect without reference to the market environment.
- If duration history predates manager tenure, clearly label those periods as "prior management" and exclude them from manager attribution.
- If category median duration data is unavailable, note this limitation and use category name as a qualitative proxy (e.g., "short-term bond" category implies a short-duration peer universe).
- Do not forecast future interest rates or imply a directional rate view.
