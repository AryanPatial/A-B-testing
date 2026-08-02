# Metric Definitions & Experiment Design

*The single source of truth for what each metric means. The dashboard, the analysis, and
the readout all reference this doc, so there's no ambiguity about "which CSAT number."*

## Metric hierarchy

An experiment needs one metric it's trying to move, and a small set it must not break.
Piling up ten co-equal metrics is how you get a result that "wins" on whichever one looks
best after the fact. This design has exactly one primary and two guardrails.

### Primary — Average Handle Time
- **Definition:** mean minutes from ticket creation to resolution, per arm.
- **Why primary:** it's the direct cost driver and the thing the feature is meant to move.
- **Direction:** lower is better. **Success bar:** ≥5% relative reduction.
- **Test:** Welch's two-sample t-test (unequal variance is the safe assumption).

### Guardrail 1 — CSAT Satisfaction Rate
- **Definition:** share of CSAT-scored tickets rating ≥4 of 5.
- **Why guardrail:** speed at the expense of satisfaction is a false economy in support.
- **Direction:** must not drop significantly. **Test:** two-proportion z-test.

### Guardrail 2 — 72-Hour Reopen Rate
- **Definition:** share of resolved tickets reopened within 72 hours.
- **Why guardrail:** a reopen means the "resolution" wasn't one — it hides cost that a
  handle-time win would otherwise take credit for.
- **Direction:** must not rise significantly. **Test:** two-proportion z-test.

### Segment watch — CSAT by ticket type (safety vs non-safety)
- **Rationale:** safety contacts are tonally sensitive; an averaged CSAT number can hide a
  concentrated harm. Pre-specified so it isn't a fishing expedition after the fact.

## Power analysis (done before launch)

Sample size is set by the **hardest thing to detect**, not the easiest. Detecting the
handle-time win needs relatively little data; detecting a small CSAT regression needs much
more. The guardrail is therefore the binding constraint — sizing only for the primary would
leave us unable to see the exact harm we most need to catch.

| Metric | Effect to detect | α | Power | n per arm |
|---|---|---|---|---|
| Handle time (primary) | 5% relative reduction | 0.05 | 0.80 | see `results/analysis.json` |
| CSAT (guardrail) | 2pp drop (70%→68%) | 0.05 | 0.80 | see `results/analysis.json` |

The binding n per arm is the larger of the two. Exact figures are computed in
`src/analyze.py` and written to `results/analysis.json` so they're reproducible, not
asserted.

## Validity checks (run before trusting any result)

- **Sample ratio mismatch:** assignment must stay near 50/50 (`sql/metrics.sql` query 1).
  A skew means broken randomization and invalidates the readout.
- **Pre-registered decision rule:** ship / hold / conditional criteria are fixed in code
  *before* results, so the recommendation can't be reverse-engineered from the data.
- **One primary metric:** avoids the "significant on at least one of many" trap.
