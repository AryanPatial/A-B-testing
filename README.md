# Support Experiment: AI-Assisted Reply Drafting

A self-directed **A/B testing and analytics project** in a rideshare **Customer Care /
Safety** context. It takes an ambiguous leadership ask, turns it into a testable hypothesis
with owned success metrics, designs and analyzes the experiment, and produces a one-page
**executive readout** with a data-driven rollout decision.

Built to demonstrate the end-to-end analyst loop: **ambiguous problem → requirements →
metrics → experiment → segmented analysis → recommendation to leadership.**

## The result (reproducible — `make all`)

The feature works, but not everywhere — a nuanced outcome that requires judgment, not a
victory lap:

| Metric | Control | Treatment | Change | |
|---|---|---|---|---|
| **Handle time** (primary) | 10.4 min | 8.6 min | **−17.7%** | ✅ clear win |
| **CSAT** (guardrail) | 69.4% | 66.2% | −3.2pp | ⚠️ harmed |
| **Reopen 72h** (guardrail) | 11.8% | 13.3% | +1.5pp | ⚠️ harmed |

**The finding that drove the decision — CSAT harm by segment:**

| Segment | Volume | CSAT change | |
|---|---|---|---|
| Safety tickets | ~12% | **−14.0pp** | serious harm |
| Non-safety tickets | ~88% | −1.7pp | minor |

**Recommendation: conditional rollout** — ship for non-safety tickets (full efficiency win,
negligible quality cost); exclude safety tickets and redesign with a human-review step
before re-testing. The overall CSAT average hid a harm concentrated entirely in the
highest-stakes contacts; segmenting is what turned "don't ship / do ship" into the right,
narrower answer.

## What this project demonstrates (mapped to the analyst loop)

- **Translate an ambiguous ask into requirements** → `docs/01_problem_framing.md` takes
  "can we use AI to respond faster?" and resolves the unstated success definition, the
  guardrails, and scope into a testable hypothesis.
- **Own the success metrics** → `docs/02_metrics.md` defines one primary + two guardrails
  with a single source of truth, and a **power analysis** where the guardrail is the binding
  constraint (detecting the small CSAT harm needs more sample than detecting the win).
- **Design & analyze the A/B test** → `src/analyze.py`: Welch's t-test (primary),
  two-proportion z-tests (guardrails), a pre-specified safety-segment cut, and a
  **pre-registered decision rule** fixed in code before results.
- **Present to leadership** → `docs/03_executive_readout.md` is a one-page readout
  (decision + why, not method) and `results/dashboard.html` is a stakeholder-facing
  dashboard.
- **SQL** → `sql/metrics.sql`: the warehouse queries behind every metric, incl. a sample-
  ratio-mismatch validity check and the segmentation query that changed the recommendation.

## Run it

```bash
pip install -r requirements.txt
python src/simulate_data.py    # -> data/experiment.csv
python src/analyze.py          # -> results/analysis.json (+ console summary)
python src/dashboard.py        # -> results/dashboard.html
pytest tests/ -v               # 7 tests incl. a negative control
```

## A note on the data

The dataset is simulated (`src/simulate_data.py`) with a **known, nuanced ground truth**, so
the analysis can be validated against truth and the repo is self-contained. The statistical
methods, the metric design, the segmentation, and the decision logic are exactly what they'd
be on real data — swap in a real experiment export with the same columns and the pipeline is
unchanged.

## Resume bullets this project supports (every number in `results/analysis.json`)

- Designed and analyzed a **randomized A/B test** (24K tickets) for an AI-assisted support
  feature, defining one primary metric and two guardrails and **sizing the test via power
  analysis** where the guardrail was the binding constraint.
- Found the feature cut handle time **17.7%** but lowered CSAT, and through **segmentation**
  showed the harm was concentrated in safety tickets (**−14pp** vs −1.7pp elsewhere),
  turning a ship/no-ship question into a **conditional-rollout recommendation**.
- **Owned the success metrics and definitions** end to end and delivered a one-page
  **executive readout** and a stakeholder **dashboard** with the rollout decision.
- Translated an ambiguous leadership ask into a testable hypothesis and requirements, with a
  **pre-registered decision rule** fixed before results to prevent post-hoc rationalization.
