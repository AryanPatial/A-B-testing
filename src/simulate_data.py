"""
Simulate the experiment dataset for the "AI-assisted reply drafting" test in Customer Care.

Scenario (see docs/01_problem_framing.md): support agents get an AI-suggested draft reply.
Hypothesis: it speeds up resolution without hurting quality.

The simulation bakes in a KNOWN, NUANCED ground truth so the analysis is checkable:
  * PRIMARY metric  (handle time): treatment is genuinely FASTER            -> real win
  * GUARDRAIL       (CSAT):        treatment is slightly LOWER               -> real cost
  * GUARDRAIL       (reopen rate): treatment slightly HIGHER on complex tix  -> real cost
  * SEGMENT effect: the CSAT harm is concentrated in SAFETY-related tickets,
                    where a templated tone lands badly -> drives the final recommendation.

This mirrors a real result an analyst has to reason about: it works, but not everywhere,
so the recommendation is a *conditional* rollout rather than "ship it."
"""
from __future__ import annotations
import numpy as np
import pandas as pd

RNG = np.random.default_rng(2024)


def simulate(n: int = 24_000) -> pd.DataFrame:
    # random assignment, ~50/50
    group = RNG.choice(["control", "treatment"], n, p=[0.5, 0.5])

    # ticket context
    channel = RNG.choice(["chat", "email", "phone"], n, p=[0.55, 0.30, 0.15])
    ticket_type = RNG.choice(
        ["billing", "ride_issue", "account", "safety", "lost_item"],
        n, p=[0.30, 0.28, 0.20, 0.12, 0.10],
    )
    is_safety = (ticket_type == "safety").astype(int)
    complexity = RNG.choice(["simple", "complex"], n, p=[0.7, 0.3])
    is_complex = (complexity == "complex").astype(int)
    treat = (group == "treatment").astype(int)

    # --- PRIMARY: handle time (minutes), lognormal-ish ---
    base_ht = 8.0 + 5.0 * is_complex + 2.0 * (channel == "phone")
    # treatment reduces handle time ~18% on average (the intended win)
    ht_mult = np.where(treat == 1, 0.82, 1.0)
    handle_time = base_ht * ht_mult * RNG.lognormal(mean=0.0, sigma=0.35, size=n)
    handle_time = handle_time.clip(0.5, 90).round(2)

    # --- GUARDRAIL 1: CSAT (1-5), modeled as satisfied (>=4) probability ---
    csat_logit = 1.05                              # ~74% base satisfaction
    csat_logit = csat_logit - 0.55 * is_complex
    csat_logit = csat_logit - 0.20 * (channel == "email")
    # treatment SLIGHTLY lowers satisfaction overall...
    csat_logit = csat_logit - 0.10 * treat
    # ...and hurts noticeably MORE on safety tickets (templated tone lands badly)
    csat_logit = csat_logit - 0.55 * treat * is_safety
    csat_logit = csat_logit + RNG.normal(0, 0.25, n)
    p_sat = 1 / (1 + np.exp(-csat_logit))
    satisfied = (RNG.random(n) < p_sat).astype(int)
    # a 1-5 score consistent with the satisfied flag
    csat = np.where(
        satisfied == 1, RNG.choice([4, 5], n, p=[0.45, 0.55]),
        RNG.choice([1, 2, 3], n, p=[0.35, 0.35, 0.30]),
    )

    # --- GUARDRAIL 2: reopen within 72h ---
    reopen_logit = -2.3 + 0.8 * is_complex
    # treatment slightly increases reopens on complex tickets (drafts miss nuance)
    reopen_logit = reopen_logit + 0.35 * treat * is_complex
    reopen_logit = reopen_logit + RNG.normal(0, 0.2, n)
    reopened = (RNG.random(n) < 1 / (1 + np.exp(-reopen_logit))).astype(int)

    return pd.DataFrame({
        "ticket_id": np.arange(1, n + 1),
        "group": group,
        "channel": channel,
        "ticket_type": ticket_type,
        "is_safety": is_safety,
        "complexity": complexity,
        "handle_time_min": handle_time,
        "csat": csat,
        "satisfied": satisfied,
        "reopened_72h": reopened,
    })


if __name__ == "__main__":
    df = simulate()
    df.to_csv("data/experiment.csv", index=False)
    print(f"Rows: {len(df):,}")
    print(df.groupby("group")[["handle_time_min", "satisfied", "reopened_72h"]].mean().round(3))
