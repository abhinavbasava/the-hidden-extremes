"""Step 15: choose the confirmatory inference method by simulation, BEFORE any AI output. v9.

Question: with the families we actually have (17, 23 or 24 candidate West
families, depending on the season rule), which interval method keeps its
promised coverage for the primary estimand, the mean over families of the
within-family difference in miss rate (AI minus IDW)?

Ingredients, all from data already in the project, none from AI output:
  family sizes      candidate high site-days per family (episodes/), either all
                    of them or at most 20 per family (a cheaper sampling design)
  IDW miss rates    drawn from the real per-region-day IDW miss rates on
                    2018-2020 West smoke-supported USG+ days (comparator data)
  true AI effects   five scenarios: none; +5 points everywhere; +10 points;
                    rare and large (10% of families +60 points); and
                    heterogeneous (normal, mean +5, SD 15 points)
  pairing           comonotone (AI and IDW tend to fail on the same hard days)
                    or independent
Methods: family t interval; percentile family bootstrap; studentized
(bootstrap-t) family bootstrap. Each is scored raw and behind the v9 guard
(at least 20 families, at least 5 families where AI and IDW differ, nonzero
spread). Reported: 95% coverage of the true mean difference, how often the
guard withholds a verdict, how often a 90% interval falsely sits inside +/-5
points when the true difference is 5 points or more, and how often the 95%
interval excludes 0.

This is a design check. It does not know how the AI will behave, and its
scenarios are assumptions, stated above.

Usage: python 15_inference_simulation.py ../episodes/candidate_smoke_episodes_v2.csv comparator_training.csv
"""
import argparse

import numpy as np
import pandas as pd
from scipy import stats

ap = argparse.ArgumentParser()
ap.add_argument("episodes")
ap.add_argument("training")
ap.add_argument("--reps", type=int, default=1000)
ap.add_argument("--boot", type=int, default=999)
ap.add_argument("--out", default="inference_simulation.csv")
a = ap.parse_args()
rng = np.random.default_rng(2026)
MIN_UNITS, MIN_DISCORD, BOUND = 20, 5, 0.05

ep = pd.read_csv(a.episodes)
ep = ep[ep.eligible & (ep.region == "West")].copy()
m0, m1 = pd.to_datetime(ep.start).dt.month, pd.to_datetime(ep.end).dt.month
windows = {"Jul-Oct": ep[m0.between(7, 10) & m1.between(7, 10)],
           "May-Oct": ep[m0.between(5, 10) & m1.between(5, 10)],
           "all months": ep}
tr = pd.read_csv(a.training)
w = tr[(tr.region == "West") & tr.smoke_usg]
p_emp = (w.idw < 35.5).groupby(w.region + w.date).mean().values  # real per-region-day IDW miss rates


def scenario(name, F):
    if name == "none":
        return np.zeros(F)
    if name == "+5 points":
        return np.full(F, 0.05)
    if name == "+10 points":
        return np.full(F, 0.10)
    if name == "rare large":
        return np.where(rng.random(F) < 0.10, 0.60, 0.0)
    return rng.normal(0.05, 0.15, F)


def intervals(d):
    F = len(d)
    mean, sd = d.mean(), d.std(ddof=1)
    se = sd / np.sqrt(F)
    out = {}
    for lvl in (0.95, 0.90):
        tq = stats.t.ppf(0.5 + lvl / 2, F - 1)
        out[("t", lvl)] = (mean - tq * se, mean + tq * se)
    idx = rng.integers(0, F, (a.boot, F))
    bs = d[idx]
    bm = bs.mean(1)
    bse = bs.std(1, ddof=1) / np.sqrt(F)
    with np.errstate(divide="ignore", invalid="ignore"):
        tstar = (bm - mean) / bse
    tstar = tstar[np.isfinite(tstar)]
    for lvl in (0.95, 0.90):
        q = (1 - lvl) / 2
        out[("percentile", lvl)] = tuple(np.quantile(bm, [q, 1 - q]))
        if se > 0 and len(tstar) > 10:
            hi_t, lo_t = np.quantile(tstar, [1 - q, q])
            out[("bootstrap-t", lvl)] = (mean - hi_t * se, mean - lo_t * se)
        else:
            out[("bootstrap-t", lvl)] = (mean, mean)
    guard = F >= MIN_UNITS and int((d != 0).sum()) >= MIN_DISCORD and sd > 0 and bm.std() > 0
    return out, guard


rows = []
for wname, sub in windows.items():
    sizes_all = sub.groupby("family_id").n_site_days.sum().values
    F = len(sizes_all)
    for sname, sizes in (("all candidate site-days", sizes_all), ("max 20 per family", np.minimum(sizes_all, 20))):
        for scen in ("none", "+5 points", "+10 points", "rare large", "heterogeneous"):
            for pairing in ("comonotone", "independent"):
                rec = {m: {"cover": 0, "verdict": 0, "cover_g": 0, "false_eq": 0, "false_eq_raw": 0, "excl0": 0}
                       for m in ("t", "percentile", "bootstrap-t")}
                for _ in range(a.reps):
                    p = rng.choice(p_emp, F)
                    q = np.clip(p + scenario(scen, F), 0, 1)
                    theta = float(np.mean(q - p))
                    d = np.empty(F)
                    for f in range(F):
                        u = rng.random(sizes[f])
                        v = u if pairing == "comonotone" else rng.random(sizes[f])
                        d[f] = (v < q[f]).mean() - (u < p[f]).mean()
                    ints, guard = intervals(d)
                    for m in rec:
                        lo, hi = ints[(m, 0.95)]
                        lo90, hi90 = ints[(m, 0.90)]
                        cov = lo <= theta <= hi
                        rec[m]["cover"] += cov
                        rec[m]["verdict"] += guard
                        rec[m]["cover_g"] += cov and guard
                        inside = (-BOUND < lo90 and hi90 < BOUND) and abs(theta) >= BOUND
                        rec[m]["false_eq"] += guard and inside
                        rec[m]["false_eq_raw"] += inside
                        rec[m]["excl0"] += guard and (lo > 0 or hi < 0)
                for m, r in rec.items():
                    rows.append({"season": wname, "families": F, "sizes": sname, "scenario": scen, "pairing": pairing,
                                 "method": m, "coverage95": r["cover"] / a.reps,
                                 "verdict_rate": r["verdict"] / a.reps,
                                 "coverage95_when_verdict": r["cover_g"] / r["verdict"] if r["verdict"] else np.nan,
                                 "false_equivalence_5pt": r["false_eq"] / a.reps,
                                 "false_equivalence_5pt_no_guard": r["false_eq_raw"] / a.reps,
                                 "excludes_zero": r["excl0"] / a.reps})
res = pd.DataFrame(rows)
res.round(4).to_csv(a.out, index=False)
summ = (res.groupby(["season", "families", "method"])
        .agg(worst_coverage=("coverage95", "min"), mean_coverage=("coverage95", "mean"),
             worst_coverage_when_verdict=("coverage95_when_verdict", "min"),
             max_false_eq_guarded=("false_equivalence_5pt", "max"),
             max_false_eq_no_guard=("false_equivalence_5pt_no_guard", "max"), mean_verdict_rate=("verdict_rate", "mean"))
        .round(3).reset_index())
print(summ.to_string(index=False))
print("\nWorst case by scenario (all-months window, all candidate site-days):")
print(res[(res.season == "all months") & (res.sizes == "all candidate site-days")]
      .pivot_table(index=["scenario", "pairing"], columns="method", values="coverage95").round(3).to_string())
print(f"\nWrote {a.out}. Assumptions, not AI behavior: see the docstring.")
