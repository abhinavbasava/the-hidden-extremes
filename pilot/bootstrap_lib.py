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


def finite_frame_interval(d, mask, y, unit, stratum, N_col="N_cell", n_col="n_cell", weight_col="design_weight",
                          level=0.95):
    """v12 (ChatGPT v11 audit: "describe the finite adjudicated frame"). Design-based interval for the
    mean over a FIXED set of units (families) of each unit's Hajek mean of y over the rows in mask.
    Only the sampling of rows within (unit, stratum) cells counts, with the finite population
    correction (1 - n/N); census cells add nothing. Taylor linearization: z = 1[mask] (y - R_u) / N_u,
    Var(R_u) = sum over cells of N^2 (1 - n/N) s_z^2 / n, and Var(mean) = sum Var(R_u) / U^2.
    Conditional on these families and on the AI's answers: it describes this frame, not future fires,
    and leaves out repeat-to-repeat AI variation. Normal reference, so approximate. Returns (low, high,
    n_cells_with_one_row, n_degenerate_cells); a sampled cell (n < N) with a single row has no variance
    estimate and is counted, not imputed. v13 (ChatGPT v12 audit): a sampled cell whose sample shows no
    spread gives zero estimated variance, which is NOT zero uncertainty (all 15 sampled days can agree while
    the unsampled ones do not); such cells are counted, and frame_hoeffding_halfwidth() is the bound to use."""
    from scipy import stats
    m = mask.astype(bool)
    w = d[weight_col].astype(float)
    u = d[unit].astype(str)
    yy = pd.Series(np.where(m, y, 0.0), index=d.index, dtype=float)
    num = (yy * w * m).groupby(u).sum()
    den = (w * m).groupby(u).sum()
    keep = den[den > 0].index
    if len(keep) < 1:
        return (np.nan, np.nan, 0)
    R = num[keep] / den[keep]
    rows = u.isin(keep)
    z = pd.Series(0.0, index=d.index)
    z[rows] = (m[rows] * (yy[rows] - u[rows].map(R))) / u[rows].map(den)
    var_u = pd.Series(0.0, index=keep)
    single = degenerate = 0
    for (uu, _), g in d[rows].groupby([u[rows], d.loc[rows, stratum].astype(str)]):
        N, n = float(g[N_col].iloc[0]), float(g[n_col].iloc[0])
        if n >= N:
            continue
        if len(g) < 2:
            single += 1
            continue
        v = z[g.index].var(ddof=1)
        degenerate += int(v <= 1e-15 and m[g.index].any())  # v13: a sampled cell whose sample shows no spread
        var_u[uu] += N ** 2 * (1 - n / N) * v / n
    se = np.sqrt(var_u.sum()) / len(keep)
    q = stats.norm.ppf(0.5 + level / 2)
    return (float(R.mean() - q * se), float(R.mean() + q * se), single, degenerate)


def frame_hoeffding_halfwidth(d, mask, unit, stratum, N_col="N_cell", n_col="n_cell", level=0.95, lower=-1.0,
                              upper=1.0):
    """v13 (derived independently by ChatGPT in its v12 audit and checked here): a conservative bound for the
    finite-frame estimate, sum over cells of a_h * (cell sample mean), with a_h = (N_h / N_unit) / U for the
    U units. Cells are sampled independently without replacement (SRSWOR) from values in [lower, upper];
    Hoeffding (1963, Theorem 4) covers SRSWOR, so
        half-width = (upper - lower) * sqrt(log(2 / alpha) / 2 * sum(a_h^2 / n_h)) over non-census cells,
    which for [-1, 1] is sqrt(2 log(40) sum a_h^2 / n_h). Census cells add nothing. It holds whatever the
    values are, including a sample that shows no spread (where the Taylor interval collapses to zero), but
    it is CONDITIONAL: on these units, on fixed potential AI answers under the frozen generation settings (one
    realization per site-day; repeat-to-repeat variation is reported separately) and on independent sampling
    within cells; it says nothing about future fires. (v15: the v12-v13 wording "recorded answers" was loose.)
    Returns (half_width, exact) where exact is False if the mask cuts through a cell (a domain estimate; the
    bound is then an approximation)."""
    m = mask.astype(bool)
    rows = d[m]
    if rows.empty:
        return (np.nan, False)
    cells = rows.groupby([rows[unit].astype(str), rows[stratum].astype(str)]).agg(N=(N_col, "first"), n=(n_col, "first"),
                                                                                 k=(N_col, "size"))
    U = cells.index.get_level_values(0).nunique()
    Nu = cells.groupby(level=0).N.transform("sum")
    a = cells.N / Nu / U
    samp = cells.n < cells.N
    s = float(((a[samp] ** 2) / cells.n[samp]).sum())
    hw = (upper - lower) * np.sqrt(np.log(2 / (1 - level)) / 2 * s)
    full = d.groupby([d[unit].astype(str), d[stratum].astype(str)]).size()
    exact = bool((cells.k == full.reindex(cells.index)).all() and (cells.k == cells.n).all())
    return (float(hw), exact)


def hoeffding_interval(x, level=0.95, lower=-1.0, upper=1.0):
    """Distribution-free reference interval for the mean of independent units bounded in
    [lower, upper] (Hoeffding 1963): mean +/- (upper - lower) * sqrt(log(2 / alpha) / (2n)).
    v12: valid for every distribution of bounded unit differences. v13 wording (ChatGPT v12
    audit): it still ASSUMES independent units drawn from the population the claim is about, so
    it is distribution-free, not assumption-free. It is conservative (a sufficient width, not a necessary one; betting intervals,
    Waudby-Smith and Ramdas 2024, are narrower), and reported beside the t interval so the
    price of the t interval's assumption is visible. Clipped to the possible range."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 1:
        return (np.nan, np.nan)
    h = (upper - lower) * np.sqrt(np.log(2 / (1 - level)) / (2 * n))
    return (max(lower, x.mean() - h), min(upper, x.mean() + h))


def tipping_point(x, level=0.95, worst=None, max_k=200):
    """How many unseen units with value `worst` would make the t interval include 0?
    v11 sensitivity for Q1. The t interval assumes the family differences are not
    dominated by rare extremes the sample can miss; this reports how fragile a claim is
    to such units. (v12 correction: Bahadur and Savage 1956 rule out distribution-free
    intervals only for unbounded variables; these differences are bounded, so
    hoeffding_interval() gives a distribution-free, conservative reference that still assumes independent units.) worst defaults to the most extreme possible value of a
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


def known_frame_estimate(d, mask, ai_miss, unit, stratum, rate_col="cell_idw_miss_rate", N_col="N_cell",
                         weight_col="design_weight"):
    """v14 (ChatGPT v13 audit): known-frame estimator of the AI-minus-IDW miss-rate difference.

    The registry computes IDW for EVERY frame site-day, so each family's IDW miss rate over the frame is
    known exactly (cell rates weighted by N_h). Only the AI miss rate is estimated from the sample, as the
    design-weighted (Hajek) rate. Returns (estimate, per-unit DataFrame with ai_rate, idw_frame_rate and
    difference). The estimate is the unweighted mean over units, as for every primary estimate."""
    m = mask.values if hasattr(mask, "values") else np.asarray(mask)
    sub = d[m].copy()
    sub["_ai"] = np.asarray(ai_miss, dtype=float)[m]
    w = sub[weight_col].astype(float)
    ai = (sub._ai * w).groupby(sub[unit]).sum() / w.groupby(sub[unit]).sum()
    cells = sub.groupby([unit, stratum]).agg(N=(N_col, "first"), r=(rate_col, "first"))
    idw = (cells.N * cells.r).groupby(level=0).sum() / cells.N.groupby(level=0).sum()
    tab = pd.DataFrame({"ai_rate": ai, "idw_frame_rate": idw})
    tab["difference"] = tab.ai_rate - tab.idw_frame_rate
    return float(tab.difference.mean()) if len(tab) else np.nan, tab


def known_frame_problems(d, mask, idw_miss, unit, stratum, rate_col="cell_idw_miss_rate", N_col="N_cell",
                         n_col="n_cell"):
    """v14: integrity checks before the known-frame estimator may be used. Returns a list of problems.
      - one frame rate per cell, between 0 and 1
      - the sampled IDW misses fit inside the cell's frame count (k_miss <= rate*N, k_hit <= (1-rate)*N)
      - a census cell (n = N) reproduces its frame rate exactly from the sampled rows
    These tie the frame counts to the same IDW arithmetic the scorer uses on the sampled rows."""
    m = mask.values if hasattr(mask, "values") else np.asarray(mask)
    sub = d[m].copy()
    sub["_idw"] = np.asarray(idw_miss, dtype=float)[m]
    probs = []
    for (u, h), g in sub.groupby([unit, stratum]):
        rates = g[rate_col].astype(float)
        if rates.nunique() != 1 or not np.isfinite(rates.iloc[0]) or not 0 <= rates.iloc[0] <= 1:
            probs.append(f"{u}/{h}: cell frame rate missing or not one value")
            continue
        N, n, r = int(g[N_col].iloc[0]), int(g[n_col].iloc[0]), float(rates.iloc[0])
        k_miss, k_hit, frame_miss = int(g._idw.sum()), int((1 - g._idw).sum()), round(r * N)
        if abs(r * N - frame_miss) > 1e-6:
            probs.append(f"{u}/{h}: frame rate {r} is not a count out of N = {N}")
        if k_miss > frame_miss or k_hit > N - frame_miss:
            probs.append(f"{u}/{h}: sampled IDW calls ({k_miss} miss, {k_hit} hit) do not fit the frame count "
                         f"({frame_miss} of {N})")
        if n == N and len(g) == N and k_miss != frame_miss:
            probs.append(f"{u}/{h}: census cell's sampled IDW misses ({k_miss}) differ from its frame count ({frame_miss})")
    return probs


def choose_frame_estimator(requested, kf_ok, kf_problems, accept_deviation=False):
    """v15 (ChatGPT v14 audit, P0): never substitute an estimator the protocol did not approve.

    requested: the plan's frame_estimator ("known_frame_idw" or "paired").
    Returns (used, deviation_note). When the approved known-frame estimator fails its integrity checks the
    scorer stops, unless the team passes --accept-estimator-deviation; then the paired estimator is used and
    every output carries the words PROTOCOL DEVIATION with the reasons. v14 fell back silently (with a
    printed note), which let an unapproved estimator carry the primary result.
    """
    if requested not in ("known_frame_idw", "paired"):
        raise SystemExit(f"REFUSED: unknown frame_estimator {requested!r} in the plan")
    if requested == "paired" or kf_ok:
        return requested, ""
    why = "; ".join(kf_problems[:3]) if kf_problems else "unknown"
    if not accept_deviation:
        raise SystemExit("REFUSED: the approved primary estimator (known_frame_idw) failed its integrity checks: "
                         f"{why}. Fix the sample or key, or rerun with --accept-estimator-deviation to report the "
                         "paired estimator as a labeled PROTOCOL DEVIATION")
    return "paired", f"PROTOCOL DEVIATION: approved known-frame estimator failed ({why}); paired estimator reported"
