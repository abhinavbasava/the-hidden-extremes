"""v9 tests for the inference guard and unit-level helpers (ChatGPT v8 audit).

Run: python tests/test_inference_guard.py
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from bootstrap_lib import (bootstrap_t_interval, clustered_mean_interval, cluster_rate,  # noqa: E402
                           inference_guard, leave_one_out, sign_flip_p, t_interval, tipping_point, unit_differences)

G = dict(min_units=20, min_discordant=5, max_empty=0.05)


def test_all_zero_differences_blocked():
    # ChatGPT's counterexample: no affected family sampled -> every difference 0 -> [0, 0]
    ok, why = inference_guard(np.zeros(23), np.zeros(999), **G)
    assert not ok and any("zero spread" in r for r in why) and any("nonzero net" in r for r in why)


def test_sparse_discordance_blocked():
    d = np.zeros(23)
    d[:3] = 0.5
    ok, why = inference_guard(d, np.random.default_rng(0).normal(0.07, 0.05, 999), **G)
    assert not ok and any("nonzero net" in r for r in why)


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


def test_sign_flip_matches_chatgpt_counterexample():
    # 24 units, 5 equal positive differences, 19 zeros: t test p ~ 0.022, exact sign-flip p = 2/32
    x = np.r_[np.full(5, 0.1), np.zeros(19)]
    assert abs(sign_flip_p(x) - 2 / 32) < 1e-12
    assert abs(stats.ttest_1samp(x, 0).pvalue - 0.0218) < 0.0005


def test_sign_flip_null_and_strong_signal():
    assert sign_flip_p(np.zeros(10)) == 1.0
    assert sign_flip_p(np.full(12, 0.2)) == 2 / 2 ** 12


def test_nonfinite_blocked():
    d = np.random.default_rng(6).normal(0.05, 0.1, 24)
    d[3] = np.nan
    ok, why = inference_guard(d, np.random.default_rng(7).normal(0.05, 0.02, 999), **G)
    assert not ok and any("non-finite" in r for r in why)


def test_bootstrap_t_symmetric_data_near_t_and_skewed_data_shifts():
    rng = np.random.default_rng(8)
    x = rng.normal(0.05, 0.1, 400)  # large, symmetric: bootstrap-t ~ t
    bt, tt = bootstrap_t_interval(x, 0.95), t_interval(x, 0.95)
    assert abs(bt[0] - tt[0]) < 0.004 and abs(bt[1] - tt[1]) < 0.004
    y = np.r_[np.zeros(17), rng.uniform(0.05, 0.6, 6)]  # sparse, right-skewed: upper limit moves out
    assert bootstrap_t_interval(y, 0.98)[1] > t_interval(y, 0.98)[1]
    assert bootstrap_t_interval(np.full(10, 0.1), 0.98) == (0.1, 0.1)


def test_design_weights_recover_cluster_rates():
    # one cluster: 2 sampled ceiling highs stand for 10 (weight 5), 8 others stand for 8 (weight 1)
    d = pd.DataFrame({"cluster": ["F1"] * 10, "x": [1, 1] + [0] * 8, "w": [5.0, 5.0] + [1.0] * 8})
    m = pd.Series(True, index=d.index)
    assert abs(cluster_rate(d, m, d.x) - 0.2) < 1e-12          # unweighted: 2 of 10 sampled rows
    assert abs(cluster_rate(d, m, d.x, d.w) - 10 / 18) < 1e-12  # weighted: 10 of 18 population rows
    u = unit_differences(d, m, d.x.astype(float), pd.Series(0.0, index=d.index), weight=d.w)
    assert abs(u.iloc[0] - 10 / 18) < 1e-12


def test_clustered_interval_wider_than_naive_when_episodes_share_a_family():
    rng = np.random.default_rng(3)
    fam_effect = rng.normal(0, 0.2, 8)
    clusters = np.repeat(np.arange(8), 4)           # 8 families x 4 episodes
    v = fam_effect[clusters] + rng.normal(0, 0.02, 32)
    lo_c, hi_c = clustered_mean_interval(v, clusters, 0.95)
    lo_n, hi_n = t_interval(v, 0.95)
    assert (hi_c - lo_c) > 1.5 * (hi_n - lo_n)
    # one episode per family: same point estimate as the plain mean
    lo1, hi1 = clustered_mean_interval(v[:8], np.arange(8), 0.95)
    assert lo1 < v[:8].mean() < hi1


def test_tipping_point_counts_unseen_opposite_units():
    rng = np.random.default_rng(11)
    x = 0.10 + rng.normal(0, 0.01, 23)               # tight positive effect
    assert tipping_point(x) == 1                      # one family at -1 erases it
    k_obs = tipping_point(x, worst=-0.10)             # a milder unseen family
    assert k_obs is not None and k_obs > 1
    neg = -0.10 + rng.normal(0, 0.01, 23)             # a negative claim tips with +1 units
    assert tipping_point(neg) == 1 and tipping_point(neg, worst=0.10) > 1
    assert tipping_point(np.r_[np.zeros(20), [0.3, -0.3, 0.0]]) == 0   # interval already spans 0


if __name__ == "__main__":
    for f in [v for k, v in dict(globals()).items() if k.startswith("test_")]:
        f()
        print("PASS", f.__name__)
