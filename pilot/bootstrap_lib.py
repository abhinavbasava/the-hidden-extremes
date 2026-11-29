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


def cluster_rate(d, mask, x, weight=None):
    """Mean over clusters of the within-cluster mean of x, among rows in mask.
    v11: with design weights (N/n per sampling cell), the within-cluster mean is
    the weighted (Hajek) mean, so oversampled strata do not dominate a cluster."""
    if not mask.any():
        return np.nan
    if weight is None:
        return float(x[mask].groupby(d.cluster[mask]).mean().mean())
    w = weight[mask]
    return float(((x[mask] * w).groupby(d.cluster[mask]).sum() / w.groupby(d.cluster[mask]).sum()).mean())


# ---------- v9: unit-level inference helpers (after the ChatGPT v8 audit) ----------
def unit_differences(d, mask, a_flag, b_flag, unit="cluster", weight=None):
    """Per-unit mean of a_flag minus mean of b_flag, among rows in mask (paired: same rows).
    v11: optional design weights give the weighted (Hajek) within-unit mean."""
    diff = a_flag[mask] - b_flag[mask]
    if weight is None:
        return diff.groupby(d.loc[mask, unit]).mean()
    w = weight[mask]
    g = d.loc[mask, unit]
    return (diff * w).groupby(g).sum() / w.groupby(g).sum()


def clustered_mean_interval(values, clusters, level):
    """Interval for the mean of sub-unit values (e.g. episodes) that nest inside
    clusters (families). v11, after the ChatGPT v10 audit: episodes in one family
    share a smoke event, so their errors are not independent. Uses the
    cluster-robust variance of the mean with a t reference on (clusters - 1) df."""
    from scipy import stats
    v = np.asarray(values, dtype=float)
    c = np.asarray(clusters)
    n, ids = len(v), np.unique(c)
    G = len(ids)
    if n < 2 or G < 2:
        return (np.nan, np.nan)
    m = v.mean()
    s = np.array([np.sum(v[c == k] - m) for k in ids])
    se = np.sqrt(G / (G - 1) * np.sum(s ** 2)) / n
    q = stats.t.ppf(0.5 + level / 2, G - 1)
    return (m - q * se, m + q * se)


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


def bootstrap_t_interval(x, level, draws=4999, seed=2026):
    """Studentized (bootstrap-t) interval for the mean of unit-level values: resample
    units, studentize each draw by its own standard error, invert the quantiles.
    v10: the Q2 equivalence interval, chosen by 15_inference_simulation.py because
    it was the only method tested that kept false equivalence at the bound <= 5%."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 2:
        return (np.nan, np.nan)
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(n)
    if not se > 0:
        return (m, m)
    bs = x[np.random.default_rng(seed).integers(0, n, (draws, n))]
    bse = bs.std(1, ddof=1) / np.sqrt(n)
    ok = bse > 0
    tstar = (bs.mean(1)[ok] - m) / bse[ok]
    if len(tstar) <= 10:
        return (m, m)
    q = (1 - level) / 2
    hi_t, lo_t = np.quantile(tstar, [1 - q, q])
    return (m - hi_t * se, m - lo_t * se)


def tipping_point(x, level=0.95, worst=None, max_k=200):
    """How many unseen units with value `worst` would make the t interval include 0?
    v11 sensitivity for Q1 (no test of a mean is valid for every distribution,
    Bahadur and Savage 1956, so we report how fragile a claim is to rare units the
    sample may have missed). worst defaults to the most extreme possible value of a
    miss-rate difference against the sign of the estimate (-1 or +1). Returns 0 if
    the interval already includes 0, None if more than max_k would be needed."""
    x = np.asarray(x, dtype=float)
    lo, hi = t_interval(x, level)
    if not (lo > 0 or hi < 0):
        return 0
    w = (-1.0 if lo > 0 else 1.0) if worst is None else float(worst)
    for k in range(1, max_k + 1):
        l2, h2 = t_interval(np.r_[x, np.full(k, w)], level)
        if l2 <= 0 <= h2:
            return k
    return None


def leave_one_out(x):
    """Mean of the unit-level values with each unit left out in turn."""
    x = np.asarray(x, dtype=float)
    return (x.sum() - x) / (len(x) - 1) if len(x) > 1 else np.array([])


def sign_flip_p(x, max_exact=20, draws=200_000, seed=2026):
    """Two-sided randomization p-value for mean(x) = 0 under sign symmetry: flip the
    sign of each unit's difference. Zero differences cannot flip and are ignored.
    Exact enumeration when 20 or fewer units are nonzero, else Monte Carlo."""
    x = np.asarray(x, dtype=float)
    nz = x[x != 0]
    if len(nz) == 0:
        return 1.0
    obs = abs(nz.sum())
    if len(nz) <= max_exact:
        # every sign pattern, the observed one included: an exact p-value
        signs = 1 - 2 * ((np.arange(2 ** len(nz))[:, None] >> np.arange(len(nz))) & 1)
        return float(np.mean(np.abs(signs @ nz) >= obs - 1e-12))
    # Monte Carlo: count the observed pattern once so p is never below 1/(draws + 1)
    signs = np.random.default_rng(seed).choice([-1, 1], (draws, len(nz)))
    return float((1 + np.sum(np.abs(signs @ nz) >= obs - 1e-12)) / (1 + draws))


def inference_guard(d_units, boot, min_units, min_discordant, max_empty, tol=1e-12):
    """Return (ok, reasons). Blocks a verdict when inputs are not finite, too few units
    contribute, too few units have a nonzero net AI-IDW difference, too many bootstrap
    draws are empty, or the unit values or the bootstrap have (near-)zero spread."""
    d = np.asarray(d_units, dtype=float)
    b = np.asarray(boot, dtype=float)
    reasons = []
    if not np.isfinite(d).all():
        reasons.append("non-finite unit differences")
        d = d[np.isfinite(d)]
    if len(d) < min_units:
        reasons.append(f"{len(d)} units contribute (minimum {min_units})")
    disc = int((np.abs(d) > tol).sum())
    if disc < min_discordant:
        reasons.append(f"{disc} units with a nonzero net AI-IDW difference (minimum {min_discordant})")
    empty = float(np.mean(~np.isfinite(b))) if len(b) else 1.0
    if empty >= max_empty:
        reasons.append(f"{empty:.1%} of bootstrap draws empty (maximum {max_empty:.0%})")
    sd_u = float(np.std(d, ddof=1)) if len(d) > 1 else 0.0
    sd_b = float(np.nanstd(b)) if np.isfinite(b).any() else 0.0
    if sd_u <= tol or sd_b <= tol:
        reasons.append("zero spread across units or draws (degenerate interval)")
    return (not reasons), reasons
