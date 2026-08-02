# Problem Framing: AI-Assisted Reply Drafting in Customer Care

*This document translates an ambiguous business request into a testable plan. It's the
step before any SQL gets written, and it's the artifact I'd align on with stakeholders
first.*

## The ask, as it arrived

> "Support costs are climbing as we grow. Can we use AI to help agents respond faster?
> Leadership wants to know if it's worth rolling out."

This is not yet answerable. It contains an implied solution ("use AI"), an unstated success
definition ("faster" — by how much? at what cost to quality?), and no scope. Shipping
against it as written would mean guessing at what "worth it" means and being wrong in a
meeting later. So the first job is to turn it into something with edges.

## Clarifying questions I would (and did, in framing) resolve with stakeholders

1. **What decision does this inform?** → Whether to roll an AI-draft feature out to all
   agents. A yes/no with conditions, not a research paper.
2. **What does "faster" mean in a number we already track?** → Average handle time per
   ticket. It's the cost driver and it's already instrumented.
3. **What must NOT get worse?** → Customer satisfaction (CSAT) and ticket reopen rate.
   Faster-but-worse is not a win in a support org; a rushed reply that reopens costs more
   than it saved. These become **guardrail metrics**.
4. **Are all tickets the same?** → No. Safety-related contacts are higher-stakes and
   tonally sensitive. Flagged as a segment to watch, not assumed uniform.
5. **What's the cost of being wrong each way?** → Rolling out a quality regression erodes
   trust at scale (bad). Not rolling out a real efficiency gain leaves money on the table
   (also bad, but recoverable). This asymmetry argues for guardrails with teeth.

## Restated as a testable hypothesis

> Providing agents an AI-suggested draft reply **reduces average handle time by ≥5%**
> **without** a significant drop in CSAT or a rise in 72-hour reopen rate.

## Success metrics (owned, single source of truth)

| Role | Metric | Definition | Bar |
|---|---|---|---|
| **Primary** | Handle time | Minutes from ticket open to resolution | ≥5% reduction |
| **Guardrail** | CSAT | % of scored tickets rating ≥4 of 5 | No significant drop |
| **Guardrail** | Reopen rate | % reopened within 72h | No significant rise |
| **Segment watch** | CSAT by ticket type | Same, split safety vs non-safety | Monitored |

Full definitions in `docs/02_metrics.md`. The decision rule is **pre-registered** (written
before seeing results) in `src/analyze.py`, so the recommendation can't be rationalized
after the fact.

## Scope and design

- **Unit:** ticket. **Assignment:** randomized ~50/50 at ticket creation.
- **Population:** all inbound tickets during the window, all channels.
- **Duration/sample:** sized by power analysis (see `02_metrics.md`) — the binding
  constraint is the guardrail (detecting a small CSAT change needs more sample than
  detecting the handle-time win).
- **Analysis:** Welch's t-test (primary), two-proportion z-tests (guardrails),
  pre-specified safety-segment cut.

## What "worth it" resolves to

A single recommendation with conditions: **ship / hold / conditional rollout**, chosen by
the pre-registered rule, with the reasoning traceable to the numbers. That's the answerable
version of the question that arrived.
