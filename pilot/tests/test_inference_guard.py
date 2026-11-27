"""v9 tests for the inference guard and unit-level helpers (ChatGPT v8 audit).

Run: python tests/test_inference_guard.py
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from bootstrap_lib import inference_guard, leave_one_out, t_interval, unit_differences  # noqa: E402

G = dict(min_units=20, min_discordant=5, max_empty=0.05)


def test_all_zero_differences_blocked():
    # ChatGPT's counterexample: no affected family sampled -> every difference 0 -> [0, 0]
    ok, why = inference_guard(np.zeros(23), np.zeros(999), **G)
    assert not ok and any("degenerate" in r for r in why) and any("differ" in r for r in why)


def test_sparse_discordance_blocked():
    d = np.zeros(23)
    d[:3] = 0.5
    ok, why = inference_guard(d, np.random.default_rng(0).normal(0.07, 0.05, 999), **G)
    assert not ok and any("differ" in r for r in why)


def test_too_few_units_blocked():
    d = np.random.default_rng(1).normal(0.05, 0.1, 17)
    ok, why = inference_guard(d, np.random.default_rng(2).normal(0.05, 0.02, 999), **G)
    assert not ok and any("units contribute" in r for r in why)


def test_healthy_case_passes():
    d = np.random.default_rng(3).normal(0.05, 0.1, 24)
    ok, why = inference_guard(d, np.random.default_rng(4).normal(0.05, 0.02, 999), **G)
    assert ok and not why


def test_t_interval_matches_scipy():
    x = np.random.default_rng(5).normal(0.1, 0.2, 23)
    lo, hi = t_interval(x, 0.95)
    ref = stats.t.interval(0.95, len(x) - 1, loc=x.mean(), scale=stats.sem(x))
    assert abs(lo - ref[0]) < 1e-12 and abs(hi - ref[1]) < 1e-12


def test_unit_differences_and_loo():
    d = pd.DataFrame({"cluster": ["A", "A", "B", "C"], "m": [True] * 4})
    a = pd.Series([1.0, 0.0, 1.0, 0.0])
    b = pd.Series([0.0, 0.0, 1.0, 1.0])
    du = unit_differences(d, d.m, a, b)
    assert du.to_dict() == {"A": 0.5, "B": 0.0, "C": -1.0}
    assert np.allclose(leave_one_out(du.values), [-0.5, -0.25, 0.25])


if __name__ == "__main__":
    for f in [v for k, v in dict(globals()).items() if k.startswith("test_")]:
        f()
        print("PASS", f.__name__)
