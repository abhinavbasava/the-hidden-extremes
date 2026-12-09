"""v14 unit tests: the known-frame estimator (ChatGPT v13 audit) and its integrity checks.
Run: python -m pytest -q pilot/tests"""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bootstrap_lib import frame_hoeffding_halfwidth, known_frame_estimate, known_frame_problems  # noqa: E402


def _frame():
    # family A: census ceiling cell (N = n = 2, IDW misses both) and a sampled open cell (N = 6, n = 3,
    # IDW misses 1 of the 6 frame rows, one of them sampled); family B: census only
    rows = [("A", "high_ceiling", 2, 2, 2 / 2, 1.0, 1.0), ("A", "high_ceiling", 2, 2, 2 / 2, 0.0, 1.0),
            ("A", "high_open", 6, 3, 1 / 6, 1.0, 1.0), ("A", "high_open", 6, 3, 1 / 6, 0.0, 0.0),
            ("A", "high_open", 6, 3, 1 / 6, 0.0, 0.0),
            ("B", "high_ceiling", 3, 3, 1.0, 1.0, 1.0), ("B", "high_ceiling", 3, 3, 1.0, 1.0, 1.0),
            ("B", "high_ceiling", 3, 3, 1.0, 0.0, 1.0)]
    d = pd.DataFrame(rows, columns=["cluster", "stratum", "N_cell", "n_cell", "cell_idw_miss_rate", "ai_miss",
                                    "idw_miss"])
    d["design_weight"] = d.N_cell / d.n_cell
    return d


def test_known_frame_estimate_by_hand():
    d = _frame()
    m = pd.Series(True, index=d.index)
    est, tab = known_frame_estimate(d, m, d.ai_miss.values, "cluster", "stratum")
    # A: AI = (2 * 1/2 + 6 * 1/3) / 8 = 0.375; exact frame IDW = (2 * 1 + 6 * 1/6) / 8 = 0.375 -> 0
    # B: AI = 2/3; IDW = 1 -> -1/3
    assert math.isclose(tab.loc["A", "ai_rate"], 0.375) and math.isclose(tab.loc["A", "idw_frame_rate"], 0.375)
    assert math.isclose(tab.loc["B", "difference"], -1 / 3)
    assert math.isclose(est, (0 - 1 / 3) / 2)
    assert known_frame_problems(d, m, d.idw_miss.values, "cluster", "stratum") == []


def test_known_frame_bound_is_half_the_paired_bound():
    d = _frame()
    m = pd.Series(True, index=d.index)
    paired = frame_hoeffding_halfwidth(d, m, "cluster", "stratum")[0]
    kf = frame_hoeffding_halfwidth(d, m, "cluster", "stratum", lower=0.0, upper=1.0)[0]
    assert kf > 0 and math.isclose(kf, paired / 2, rel_tol=1e-12)


def test_known_frame_problems_catch_inconsistent_frames():
    d = _frame()
    m = pd.Series(True, index=d.index)
    bad = d.copy()
    bad.loc[bad.stratum == "high_open", "cell_idw_miss_rate"] = 0.0  # frame says no IDW miss, sample shows one
    assert any("do not fit" in p for p in known_frame_problems(bad, m, bad.idw_miss.values, "cluster", "stratum"))
    bad = d.copy()
    bad.loc[(bad.cluster == "B"), "cell_idw_miss_rate"] = 2 / 3  # census cell disagrees with its own rows
    assert any("census cell" in p for p in known_frame_problems(bad, m, bad.idw_miss.values, "cluster", "stratum"))
    bad = d.copy()
    bad.loc[2, "cell_idw_miss_rate"] = 0.5  # two different rates in one cell
    assert any("not one value" in p for p in known_frame_problems(bad, m, bad.idw_miss.values, "cluster", "stratum"))
    bad = d.copy()
    bad.loc[bad.stratum == "high_open", "cell_idw_miss_rate"] = 0.25  # 1.5 of 6 rows: not a count
    assert any("not a count" in p for p in known_frame_problems(bad, m, bad.idw_miss.values, "cluster", "stratum"))


def test_census_frame_gives_zero_sampling_bound():
    d = _frame()
    d = d[d.n_cell == d.N_cell]
    hw, exact = frame_hoeffding_halfwidth(d, pd.Series(True, index=d.index), "cluster", "stratum", lower=0, upper=1)
    assert hw == 0.0 and exact
    est, _ = known_frame_estimate(d, pd.Series(True, index=d.index), d.ai_miss.values, "cluster", "stratum")
    assert np.isfinite(est)


def test_constant_scaling_of_design_weights_does_not_change_known_frame_estimate():
    d = _frame()
    m = pd.Series(True, index=d.index)
    est1, _ = known_frame_estimate(d, m, d.ai_miss.values, "cluster", "stratum")
    scaled = d.copy()
    scaled["design_weight"] *= 2.0
    est2, _ = known_frame_estimate(scaled, m, scaled.ai_miss.values, "cluster", "stratum")
    assert math.isclose(est1, est2, rel_tol=0, abs_tol=1e-12)
