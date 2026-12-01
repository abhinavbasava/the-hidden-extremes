"""Synthetic tests for 07_sample_confirmatory.py (v11). No real data."""
import importlib.util
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sampler", os.path.join(HERE, "..", "07_sample_confirmatory.py"))
sampler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sampler)
sys.path.insert(0, os.path.join(HERE, "..", "..", "pilot"))
from bootstrap_lib import cluster_rate  # noqa: E402


def registry(n_fam=3, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for f in range(n_fam):
        for i in range(60):
            high = i < 40
            ceil = (i % 4 == 0)
            rows.append({"site": f"S{f}-{i}", "date": f"2023-08-{1 + i % 28:02d}", "family_id": f"F{f}",
                         "episode_id": f"E{f}", "region": "West", "truth_pm25": 50.0 if high else 10.0,
                         "high": high, "ceiling": ceil, "eligible_row": True, "adjudication_source": "human",
                         "n_neighbors": 4, "miss": bool(rng.random() < (0.9 if ceil else 0.2)),
                         # v14: IDW below the line on every ceiling row and on some open rows
                         "idw": 20.0 if ceil else (30.0 + i % 20)})
    return pd.DataFrame(rows)


def test_census_when_cap_exceeds_cells():
    s, cells = sampler.sample(registry(), cap=1000, seed=1)
    assert len(s) == 180 and (cells.N == cells.n).all() and np.allclose(s.design_weight, 1)


def test_design_weights_recover_family_rates():
    reg = registry()
    s, _ = sampler.sample(reg, cap=3, seed=4)  # ceiling highs census, others capped at 3
    hi_s = s[s.high]
    est = cluster_rate(hi_s.assign(cluster=hi_s.family_id), pd.Series(True, index=hi_s.index),
                       hi_s.miss.astype(float), hi_s.design_weight)
    hi_r = reg[reg.high]
    truth = hi_r.groupby("family_id").miss.mean().mean()
    naive = hi_s.groupby("family_id").miss.mean().mean()
    # the ceiling cells are oversampled, so the unweighted rate drifts toward their 90% miss rate
    assert abs(est - truth) < abs(naive - truth)


def test_target_ids_are_not_in_family_order():
    s, _ = sampler.sample(registry(n_fam=6), cap=10, seed=2)
    fam_by_id = s.sort_values("target_id").family_id.tolist()
    assert fam_by_id != sorted(fam_by_id)
    assert s.target_id.is_unique


def test_refuses_duplicates_and_bad_years():
    reg = registry()
    dup = pd.concat([reg, reg.iloc[[0]]])
    for bad in (dup, reg.assign(date="2019-08-01")):
        try:
            sampler.sample(bad, cap=5, seed=1)
            raise AssertionError("should refuse")
        except ValueError:
            pass


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("PASS: sampler tests")


def test_v14_frame_idw_counts_and_open_high_census():
    # ChatGPT v13 audit: the known-frame estimator needs the EXACT frame IDW miss count of every cell
    reg = registry()
    s, cells = sampler.sample(reg, cap=3, seed=5, open_high_cap=None)  # census of every high cell
    for r in cells.itertuples():
        g = reg[(reg.family_id == r.family_id) & (reg.high == r.high) & (reg.ceiling == r.ceiling)]
        assert r.idw_miss_N == int((g.idw.round(3) < 35.5).sum())
        assert r.n == (r.N if r.high else min(3, r.N))
    sub = s.groupby(["family_id", "high", "ceiling"]).cell_idw_miss_rate.nunique()
    assert (sub == 1).all()  # one exact rate per cell
    hi = s[s.high]
    assert np.allclose(hi.groupby(["family_id", "ceiling"]).apply(lambda g: (g.idw.round(3) < 35.5).mean(),
                                                                  include_groups=False),
                       hi.groupby(["family_id", "ceiling"]).cell_idw_miss_rate.first())  # census: sample = frame
    s2, c2 = sampler.sample(reg, cap=3, seed=5, open_high_cap=7)
    assert (c2[c2.high & ~c2.ceiling].n == 7).all() and (c2[~c2.high].n == 3).all()


def test_v14_missing_idw_refused():
    bad = registry()
    bad.loc[0, "idw"] = np.nan
    try:
        sampler.sample(bad, cap=3, seed=1)
    except ValueError as e:
        assert "IDW" in str(e)
    else:
        raise AssertionError("a frame row without IDW must be refused")


def test_v16_threshold_rule_matches_epa_truncation_and_refuses_ambiguous_idw():
    import math
    import pytest
    # EPA truncates daily PM2.5 to one decimal before comparing with a breakpoint; on the 0.1 grid that is the
    # same as comparing the raw value with >= 35.5
    for x in (35.44, 35.45, 35.49, 35.4999, 35.5, 35.55, 35.59, 70.05, 208.75):
        assert (math.floor(x * 10 + 1e-9) / 10 >= 35.5) == (x >= 35.5)
    assert list(sampler.idw_miss(pd.Series([35.49, 35.5, 35.501, 20.0]))) == [True, False, False, True]
    with pytest.raises(SystemExit, match="rounding and EPA's one-decimal truncation disagree"):
        sampler.idw_miss(pd.Series([35.4996]))
