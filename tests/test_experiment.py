"""Tests pinning the experiment logic — statistical correctness and the decision rule."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from simulate_data import simulate
from analyze import primary_metric, guardrails, segmentation, decision, power_analysis


def test_randomization_is_balanced():
    df = simulate(10000)
    counts = df["group"].value_counts(normalize=True)
    assert abs(counts["control"] - 0.5) < 0.03      # ~50/50 assignment


def test_primary_shows_faster_treatment():
    df = simulate(15000)
    r = primary_metric(df)
    assert r["abs_change"] < 0                        # treatment is faster
    assert r["significant"]
    assert r["rel_change_pct"] < -5                   # beats the 5% bar


def test_guardrails_detect_the_known_harm():
    df = simulate(15000)
    g = guardrails(df)
    assert g["csat"]["abs_change_pp"] < 0             # CSAT drops (known ground truth)
    assert g["reopen"]["abs_change_pp"] > 0           # reopens rise


def test_harm_is_concentrated_in_safety():
    """The core insight: safety CSAT harm >> non-safety CSAT harm."""
    df = simulate(20000)
    s = segmentation(df)
    assert abs(s["safety"]["csat_abs_change_pp"]) > abs(s["non_safety"]["csat_abs_change_pp"])
    assert s["safety"]["significant"]


def test_decision_is_conditional_rollout():
    df = simulate(20000)
    p, g, s = primary_metric(df), guardrails(df), segmentation(df)
    d = decision(p, g, s)
    assert d["primary_win"] and d["guardrail_harm"]
    assert "CONDITIONAL" in d["recommendation"]


def test_power_guardrail_is_binding():
    """The guardrail needs more sample than the primary — sizing must reflect that."""
    pw = power_analysis()
    assert pw["guardrail_n_per_arm"] > pw["primary_n_per_arm"]
    assert pw["binding_n_per_arm"] == pw["guardrail_n_per_arm"]


def test_null_effect_when_labels_scrambled():
    """Scramble group labels -> primary effect should vanish (guards false positives)."""
    df = simulate(15000)
    df["group"] = np.random.default_rng(0).permutation(df["group"].values)
    r = primary_metric(df)
    assert r["p_value"] > 0.01
