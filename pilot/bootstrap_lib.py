"""Cluster bootstrap helpers shared by 10_score.py and tests/test_cluster_bootstrap.py.

A cluster bootstrap draws whole clusters WITH replacement. A cluster drawn twice
must count twice. If the drawn rows keep their original cluster label, a later
groupby("cluster") merges the two copies into one group and the duplicate
disappears from a cluster-weighted mean, which makes intervals too narrow (the v6
bug ChatGPT found). resample_clusters() gives every drawn occurrence its own label.
"""
import numpy as np
import pandas as pd


def resample_clusters(groups, clusters, rng):
    """groups: {cluster id: rows}. Returns one bootstrap sample, one label per draw."""
    sampled = rng.choice(clusters, len(clusters))
    s = pd.concat([groups[k].assign(cluster=i) for i, k in enumerate(sampled)], ignore_index=True)
    assert s.cluster.nunique() == len(sampled), "bootstrap lost cluster multiplicity"
    return s


def cluster_rate(d, mask, x):
    """Mean over clusters of the within-cluster mean of x, among rows in mask."""
    if not mask.any():
        return np.nan
    return float(x[mask].groupby(d.cluster[mask]).mean().mean())


# ---------- v9: unit-level inference helpers (after the ChatGPT v8 audit) ----------
def unit_differences(d, mask, a_flag, b_flag, unit="cluster"):
    """Per-unit mean of a_flag minus mean of b_flag, among rows in mask (paired: same rows)."""
    return (a_flag[mask] - b_flag[mask]).groupby(d.loc[mask, unit]).mean()


def t_interval(x, level):
    """Two-sided t interval for the mean of unit-level values."""
    from scipy import stats
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 2:
        return (np.nan, np.nan)
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(n)
    q = stats.t.ppf(0.5 + level / 2, n - 1)
    return (m - q * se, m + q * se)


def leave_one_out(x):
    """Mean of the unit-level values with each unit left out in turn."""
    x = np.asarray(x, dtype=float)
    return (x.sum() - x) / (len(x) - 1) if len(x) > 1 else np.array([])


def inference_guard(d_units, boot, min_units, min_discordant, max_empty):
    """Return (ok, reasons). Blocks a verdict when too few units contribute, too few
    units show any AI-IDW difference, too many bootstrap draws are empty, or the
    unit values or the bootstrap have zero spread (a degenerate [x, x] interval)."""
    d = np.asarray(d_units, dtype=float)
    b = np.asarray(boot, dtype=float)
    reasons = []
    if len(d) < min_units:
        reasons.append(f"{len(d)} units contribute (minimum {min_units})")
    disc = int((d != 0).sum())
    if disc < min_discordant:
        reasons.append(f"{disc} units where AI and IDW differ at all (minimum {min_discordant})")
    empty = float(np.mean(~np.isfinite(b))) if len(b) else 1.0
    if empty >= max_empty:
        reasons.append(f"{empty:.1%} of bootstrap draws empty (maximum {max_empty:.0%})")
    sd_u = float(np.std(d, ddof=1)) if len(d) > 1 else 0.0
    sd_b = float(np.nanstd(b)) if np.isfinite(b).any() else 0.0
    if sd_u == 0 or sd_b == 0:
        reasons.append("zero spread across units or draws (degenerate interval)")
    return (not reasons), reasons
