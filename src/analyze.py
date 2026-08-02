"""
Experiment analysis for the AI-assisted reply-drafting test.

Produces the numbers behind the readout:
  1. Pre-experiment POWER ANALYSIS   (what sample did we need?)
  2. PRIMARY metric test              (handle time: Welch's t-test + effect size)
  3. GUARDRAIL tests                  (CSAT: two-proportion z; reopen: z)
  4. SEGMENTATION                     (where is the CSAT harm concentrated?)
  5. DECISION rule                    (ship / conditional / hold, by explicit criteria)

Everything is written to results/ so the readout and resume cite reproducible figures.
"""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import TTestIndPower, NormalIndPower
from statsmodels.stats.proportion import proportions_ztest, proportion_effectsize


# ------------------------------------------------------------------ power
def power_analysis() -> dict:
    """Sample size we planned for BEFORE running (documented, not back-fit)."""
    # primary metric: detect a 5% relative reduction in handle time.
    # baseline mean ~10.4 min, sd ~4.2 -> 5% = 0.52 min -> standardized effect:
    effect_ht = 0.52 / 4.2
    n_ht = TTestIndPower().solve_power(effect_size=effect_ht, alpha=0.05, power=0.80,
                                       alternative="two-sided")
    # guardrail: detect a 2pp drop in CSAT from a 70% baseline
    effect_csat = abs(proportion_effectsize(0.70, 0.68))
    n_csat = NormalIndPower().solve_power(effect_size=effect_csat, alpha=0.05, power=0.80)
    return {
        "primary_mde": "5% relative reduction in handle time",
        "primary_n_per_arm": int(np.ceil(n_ht)),
        "guardrail_mde": "2pp drop in CSAT (70% -> 68%)",
        "guardrail_n_per_arm": int(np.ceil(n_csat)),
        "binding_n_per_arm": int(np.ceil(max(n_ht, n_csat))),
    }


# ------------------------------------------------------------------ primary
def primary_metric(df: pd.DataFrame) -> dict:
    c = df.loc[df.group == "control", "handle_time_min"]
    t = df.loc[df.group == "treatment", "handle_time_min"]
    # Welch's t-test (unequal variances) — the safe default for two-sample means
    stat, p = stats.ttest_ind(t, c, equal_var=False)
    # Cohen's d
    pooled_sd = np.sqrt(((len(c) - 1) * c.var() + (len(t) - 1) * t.var()) /
                        (len(c) + len(t) - 2))
    d = (t.mean() - c.mean()) / pooled_sd
    return {
        "metric": "handle_time_min",
        "control_mean": round(float(c.mean()), 3),
        "treatment_mean": round(float(t.mean()), 3),
        "abs_change": round(float(t.mean() - c.mean()), 3),
        "rel_change_pct": round(float((t.mean() / c.mean() - 1) * 100), 1),
        "t_stat": round(float(stat), 2),
        "p_value": float(p),
        "cohens_d": round(float(d), 3),
        "significant": bool(p < 0.05),
    }


# ------------------------------------------------------------------ guardrails
def _prop_test(df, col):
    tbl = df.groupby("group")[col].agg(["sum", "count"])
    succ = np.array([tbl.loc["treatment", "sum"], tbl.loc["control", "sum"]])
    nobs = np.array([tbl.loc["treatment", "count"], tbl.loc["control", "count"]])
    stat, p = proportions_ztest(succ, nobs)
    p_t, p_c = succ[0] / nobs[0], succ[1] / nobs[1]
    return {
        "metric": col,
        "control_rate": round(float(p_c), 4),
        "treatment_rate": round(float(p_t), 4),
        "abs_change_pp": round(float((p_t - p_c) * 100), 2),
        "p_value": float(p),
        "significant": bool(p < 0.05),
    }


def guardrails(df: pd.DataFrame) -> dict:
    return {"csat": _prop_test(df, "satisfied"),
            "reopen": _prop_test(df, "reopened_72h")}


# ------------------------------------------------------------------ segmentation
def segmentation(df: pd.DataFrame) -> dict:
    """Where is the CSAT harm concentrated? This drives the recommendation."""
    out = {}
    for label, mask in [("safety", df.is_safety == 1),
                        ("non_safety", df.is_safety == 0)]:
        seg = df[mask]
        res = _prop_test(seg, "satisfied")
        out[label] = {"n": int(len(seg)),
                      "csat_abs_change_pp": res["abs_change_pp"],
                      "p_value": res["p_value"],
                      "significant": res["significant"]}
    return out


# ------------------------------------------------------------------ decision
def decision(primary, guard, seg) -> dict:
    """
    Explicit, pre-registered decision rule:
      SHIP        if primary wins AND no guardrail is significantly harmed
      HOLD        if primary does not win
      CONDITIONAL if primary wins BUT a guardrail is harmed in an identifiable segment
                  (roll out where it helps, exclude where it hurts)
    """
    primary_win = primary["significant"] and primary["abs_change"] < 0
    csat_harm = guard["csat"]["significant"] and guard["csat"]["abs_change_pp"] < 0
    reopen_harm = guard["reopen"]["significant"] and guard["reopen"]["abs_change_pp"] > 0
    harm = csat_harm or reopen_harm
    safety_concentrated = seg["safety"]["significant"] and (
        abs(seg["safety"]["csat_abs_change_pp"]) >
        abs(seg["non_safety"]["csat_abs_change_pp"]))

    if not primary_win:
        rec = "HOLD — primary metric did not improve significantly."
    elif harm and safety_concentrated:
        rec = ("CONDITIONAL ROLLOUT — ship for non-safety tickets (clear handle-time win, "
               "no material CSAT harm); exclude safety tickets, where CSAT drops "
               "significantly. Re-test safety with a human-review step.")
    elif harm:
        rec = "HOLD — primary win is offset by a guardrail regression; iterate before rollout."
    else:
        rec = "SHIP — primary improves with no guardrail harm."
    return {"primary_win": primary_win, "guardrail_harm": harm,
            "harm_concentrated_in_safety": bool(safety_concentrated),
            "recommendation": rec}


def main():
    df = pd.read_csv("data/experiment.csv")
    results = {
        "n_total": int(len(df)),
        "n_per_arm": int(df.group.value_counts().min()),
        "power": power_analysis(),
        "primary": primary_metric(df),
        "guardrails": guardrails(df),
        "segmentation": segmentation(df),
    }
    results["decision"] = decision(results["primary"], results["guardrails"],
                                   results["segmentation"])
    with open("results/analysis.json", "w") as f:
        json.dump(results, f, indent=2)

    p, g, s, d = (results["primary"], results["guardrails"],
                  results["segmentation"], results["decision"])
    print(f"PRIMARY  handle time: {p['control_mean']} -> {p['treatment_mean']} min "
          f"({p['rel_change_pct']}%), p={p['p_value']:.1e}, d={p['cohens_d']}")
    print(f"GUARD    CSAT: {g['csat']['control_rate']:.1%} -> {g['csat']['treatment_rate']:.1%} "
          f"({g['csat']['abs_change_pp']}pp), p={g['csat']['p_value']:.1e}")
    print(f"GUARD    reopen: {g['reopen']['control_rate']:.1%} -> {g['reopen']['treatment_rate']:.1%} "
          f"({g['reopen']['abs_change_pp']}pp), p={g['reopen']['p_value']:.1e}")
    print(f"SEGMENT  CSAT safety: {s['safety']['csat_abs_change_pp']}pp "
          f"(p={s['safety']['p_value']:.1e}) vs non-safety {s['non_safety']['csat_abs_change_pp']}pp")
    print(f"DECISION {d['recommendation']}")


if __name__ == "__main__":
    main()
