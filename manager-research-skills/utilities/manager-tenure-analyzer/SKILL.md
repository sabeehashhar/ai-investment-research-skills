# Manager Tenure Analyzer

## Purpose

Auto-detects all manager transitions for a fund and calculates per-manager performance statistics, annotated with transition markers. Enables analysts to isolate how the fund performed under each stewardship period without conflating eras — particularly important when a strategy has changed hands multiple times or when evaluating whether the current manager's track record is representative.

---

## Step 1 — Fund Identification and Manager History

Identify the fund by name or ticker. Retrieve:
- The **current manager name** and **start date**
- The **full manager history**: for each manager, their name, start date, and end date

If the data provider returns only the current manager, supplement with analyst research commentary, which typically describes prior manager transitions in the People section.

Document each distinct manager period as a named era: e.g., "Manager A (2010–2016)", "Manager B (2016–2021)", "Current Manager (2021–present)".

---

## Step 2 — Per-Period Data Retrieval

For each manager period identified in Step 1, retrieve:
- **Fund return** for that exact period (annualized if > 1 year)
- **Benchmark return** for the same period
- **Category return** for the same period
- **Excess return** = fund return minus benchmark return
- **Sharpe ratio** for that period
- **Tracking error** for that period
- **Up-capture ratio** for that period
- **Down-capture ratio** for that period
- **Percentile rank** vs. category peers for that period

Where exact-period data is unavailable, use the closest available trailing-period data that aligns with the manager transition dates and note any approximation.

---

## Step 3 — Timeline Construction and Analysis

Build a structured manager timeline:

**Transition annotations:**
- Mark each manager change with the date and, if known, the reason (retirement, promotion, departure) sourced from analyst research
- Flag any period shorter than 3 years as **"Limited Sample — interpret with caution"**

**Per-era summary for each manager period:**
- Annualized excess return vs. benchmark
- Risk-adjusted return (Sharpe ratio)
- Category percentile rank (lower = better; note convention used)
- Up-capture and down-capture — positive asymmetry (high up-capture, lower down-capture) is favorable

**Market cycle assessment for current manager:**
- Determine whether the current manager's tenure includes at least one full market cycle — defined as a peak-to-trough drawdown of 20%+ followed by a recovery to prior highs
- If yes, note which cycle(s) were covered
- If no, flag as **"No full market cycle in current manager's tenure"** — a material limitation for evaluating risk-adjusted performance

**Continuity flag:**
- If analyst research mentions a change in investment philosophy or process at the time of a manager transition, flag that era boundary as a **process change**, not just a personnel change. Statistics before that date may not reflect the current strategy.

---

## Step 4 — Output

Produce the following:

1. **Manager timeline table** — columns: Manager Name | Tenure Start | Tenure End | Period Fund Return (ann.) | Benchmark Return (ann.) | Excess Return | Percentile Rank | Sharpe Ratio | Sample Flag.
2. **Era narratives** — 2–3 sentences per manager period summarizing the quantitative picture and any qualitative context from analyst research (e.g., process continuity, team changes).
3. **Continuity note** — did the investment process remain consistent across transitions? Were there co-managers who provided continuity?
4. **Current manager assessment note** — includes market cycle coverage flag and whether the current track record is sufficient for statistical inference.

---

## Step 5 — Guardrails

- **Never rank managers by name or compare them directly** (e.g., "Manager A was better than Manager B"). Present statistics per period without editorial ranking.
- Flag any period under 3 years explicitly as **low-confidence** — short periods are statistically unreliable and can be dominated by a single market event.
- Do not extrapolate future performance from any manager era.
- If manager history data is incomplete or unavailable beyond the current manager, state this clearly and note what supplementary sources (e.g., analyst research) were used to reconstruct the timeline.
- Percentile rank convention (lower = better vs. higher = better) must be stated explicitly in the output.
