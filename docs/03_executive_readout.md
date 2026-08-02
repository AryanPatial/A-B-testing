# Executive Readout: AI-Assisted Reply Drafting

**Audience:** Support leadership + Product sponsor
**Decision requested:** Roll out AI-draft to all agents — yes / no / conditional
**Recommendation:** **Conditional rollout** — ship for non-safety tickets now; hold safety pending redesign.

*(One page. The detail sits underneath in the analysis; leadership gets the decision and the
why, not the method.)*

---

## Bottom line

The AI-draft feature **works — it cuts handle time ~18%** — but it **lowers satisfaction on
safety tickets sharply**, and that harm is **concentrated, not spread out**. So the right
move isn't "ship" or "kill." It's **ship where it helps and pause where it hurts.**

## What we found

**Primary — Handle time: 10.4 → 8.6 min, a 17.7% reduction (p < 0.001).**
A large, unambiguous efficiency win, well beyond the 5% bar we set. This is real money at
our contact volume.

**Guardrail — CSAT: 69.4% → 66.2%, down 3.2pp overall (p < 0.001).**
A real drop — but the average hides the actual story, which is in the segments.

**Guardrail — Reopen rate: 11.8% → 13.3%, up 1.5pp (p < 0.001).**
Small but real, driven by complex tickets where drafts miss nuance.

## The finding that changes the decision

Splitting CSAT by ticket type:

| Segment | Share of volume | CSAT change | Read |
|---|---|---|---|
| **Safety tickets** | ~12% | **−14.0 pp** | Serious, unacceptable harm |
| Non-safety tickets | ~88% | −1.7 pp | Statistically detectable, but small |

**Nearly all the damage is in safety tickets.** A templated draft lands badly when someone
is reporting a safety incident — exactly where tone and human judgment matter most. On the
other 88% of volume, the CSAT dip is minor while the handle-time win is full-sized.

## Recommendation

1. **Ship AI-draft for non-safety tickets now.** Capture the efficiency win where the
   quality cost is negligible.
2. **Exclude safety tickets from AI-draft.** The 14pp CSAT drop is not worth any handle-time
   saving on our highest-stakes contacts.
3. **Redesign for safety, then re-test.** Try AI-draft as a *starting point requiring human
   edit and approval* on safety tickets, and run a follow-up experiment scoped to that
   segment before rolling out there.

## Why not just ship everywhere

The overall handle-time win is tempting, but averaging it across segments would hide a real
harm to the customers we can least afford to get wrong. Rolling out to safety would trade a
few seconds of agent time for a measurable drop in satisfaction on incidents — a bad trade
at any volume.

## What I'd watch after rollout

Handle time and CSAT tracked daily by segment on the dashboard, plus reopen rate on complex
tickets, with an automatic flag if non-safety CSAT drifts past the small effect we measured.

*Numbers reproducible from `src/analyze.py` → `results/analysis.json`.*
