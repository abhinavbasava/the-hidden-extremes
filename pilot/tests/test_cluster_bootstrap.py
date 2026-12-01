"""Regression test for the v6 cluster-bootstrap bug (found in the ChatGPT v6 audit).

Run: python -m pytest tests/  (or: python tests/test_cluster_bootstrap.py)
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from bootstrap_lib import cluster_rate, resample_clusters  # noqa: E402


def toy():
    # cluster A: 1 site-day, missed (x=1); B: 1 site-day, caught; C: 2 site-days, caught
    return pd.DataFrame({"cluster": ["A", "B", "C", "C"], "x": [1.0, 0.0, 0.0, 0.0]})


class FixedRng:
    """Stands in for numpy's Generator: always draws A, A, B."""
    def choice(self, clusters, n):
        return np.array(["A", "A", "B"])


def test_duplicate_draw_counts_twice():
    d = toy()
    groups = {k: g for k, g in d.groupby("cluster")}
    s = resample_clusters(groups, list(groups), FixedRng())
    assert s.cluster.nunique() == 3
    # A counted twice, B once: cluster-weighted miss rate = (1 + 1 + 0) / 3
    assert abs(cluster_rate(s, s.x.notna(), s.x) - 2 / 3) < 1e-12


def test_v6_bug_would_have_failed():
    d = toy()
    groups = {k: g for k, g in d.groupby("cluster")}
    s_bug = pd.concat([groups[k] for k in ["A", "A", "B"]], ignore_index=True)  # v6: labels kept
    assert abs(cluster_rate(s_bug, s_bug.x.notna(), s_bug.x) - 1 / 2) < 1e-12  # duplicate lost


def test_interval_width_on_random_data():
    rng = np.random.default_rng(0)
    d = pd.DataFrame({"cluster": np.repeat(np.arange(20), 3), "x": rng.integers(0, 2, 60).astype(float)})
    groups = {k: g for k, g in d.groupby("cluster")}
    fixed, buggy = [], []
    for _ in range(500):
        sampled = rng.choice(list(groups), len(groups))
        s = pd.concat([groups[k].assign(cluster=i) for i, k in enumerate(sampled)], ignore_index=True)
        b = pd.concat([groups[k] for k in sampled], ignore_index=True)
        fixed.append(cluster_rate(s, s.x.notna(), s.x))
        buggy.append(cluster_rate(b, b.x.notna(), b.x))
    assert np.std(fixed) > np.std(buggy)  # the bug understates uncertainty


if __name__ == "__main__":
    for f in (test_duplicate_draw_counts_twice, test_v6_bug_would_have_failed, test_interval_width_on_random_data):
        f()
        print("PASS", f.__name__)
