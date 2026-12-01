"""Step 15: choose the confirmatory inference method by simulation, BEFORE any AI output. v10.

Question: with the families we actually have (22 or 23 candidate West
families in the v10 rebuild, May-October or all months), which interval method keeps its
promised coverage for the primary estimand, the mean over families of the
within-family difference in miss rate (AI minus IDW)?

Ingredients, all from data already in the project, none from AI output:
  family sizes      candidate high site-days per family (episodes/), either all
                    of them or at most 20 per family (a cheaper sampling design)
  IDW miss rates    drawn from the real per-region-day IDW miss rates on
                    2018-2020 West smoke-supported USG+ days (comparator data)
  true AI effects   five scenarios: none; a shift that puts the population
                    difference exactly at the 5-point equivalence bound; a
                    shift that puts it at 10 points; rare and large (10% of
                    families +60 points); and heterogeneous (normal, mean +5,
                    SD 15 points). v10 fix: miss rates cap at 100%, and about
                    a quarter of real West region-days already have IDW
                    missing 95% or more, so a plain "+5 points" shift gave a
                    population difference of only 3.6 points and the
                    false-equivalence check never tested the bound itself.
                    The two shift scenarios are now calibrated on the real
                    miss rates so their population difference is exact.
  pairing           comonotone (AI and IDW fail on the same hard days),
                    independent, or countermonotone (they fail on different
                    days; v10, after the ChatGPT v9 audit)
  within-family     days independent, or in blocks of 5 that share one draw
                    (v10: correlated days inside a smoke event)
Two estimands (v10): the REALIZED mean difference over the families actually
drawn (inference about these events) and the FIXED population mean over all
possible families (inference about smoke families in general).
Methods: family t interval; percentile family bootstrap; studentized
(bootstrap-t) family bootstrap. Each is scored raw and behind the guard (at
least 20 families, at least 5 with a nonzero net difference, nonzero spread).
Q1 rule (v10): interval excludes 0 AND a sign-flip randomization test gives
p < 0.05 (Monte Carlo, 2,000 flips per run here; exact in the scorer for 20 or
fewer nonzero units). Reported: 95% coverage of the true mean difference, how often the
guard withholds a verdict, how often a 90% interval falsely sits inside +/-5
points when the true difference is 5 points or more, and how often the 95%
interval excludes 0.

v10 results (500 runs per cell, 22-23 families; inference_simulation_q2_rule.csv):
  Q1 rule, no true difference: worst false-positive rate 4.0% (t + sign-flip).
  Q2, true gap exactly at the bound, worst false-equivalence rate:
    90% t 17.6% / 18.6% (5 / 9 points); 98% t 8.8% / 10.0%;
    90% bootstrap-t 8.4% / 11.2%; 95% bootstrap-t 5.4% / 6.4%;
    98% bootstrap-t 2.4% / 3.2%  <- the only rule tested at or below 5% for both.
  The failures sit in the comonotone cells: AI misses on IDW's missed days plus
  a few more, which the ceiling diagnostic suggests is the realistic case.
  Price of the 98% bootstrap-t: with no true difference it shows equivalence in
  2.8% of runs at 5 points and 17.3% at 9 points.
  t-interval coverage of the realized difference: 0.79 to 1.00; of the
  population difference: down to 0.74 (all months) when effects are rare and large.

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
ap.add_argument("--reps", type=int, default=500)
ap.add_argument("--boot", type=int, default=999)
ap.add_argument("--out", default="inference_simulation.csv")
a = ap.parse_args()
rng = np.random.default_rng(2026)
MIN_UNITS, MIN_DISCORD, BOUND = 20, 5, 0.05

ep = pd.read_csv(a.episodes)
ep = ep[ep.eligible & (ep.region == "West")].copy()
m0, m1 = pd.to_datetime(ep.start).dt.month, pd.to_datetime(ep.end).dt.month
windows = {"May-Oct": ep[m0.between(5, 10) & m1.between(5, 10)], "all months": ep}
tr = pd.read_csv(a.training)
w = tr[(tr.region == "West") & tr.smoke_usg]
p_emp = (w.idw < 35.5).groupby(w.region + w.date).mean().values  # real per-region-day IDW miss rates


def calibrated_shift(target):
    """Shift s with mean(min(s, 1 - p)) = target over the real per-region-day IDW miss rates."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if np.mean(np.minimum(mid, 1 - p_emp)) < target else (lo, mid)
    return (lo + hi) / 2


SHIFT = {"at the 5-pt bound": calibrated_shift(0.05), "at the 9-pt bound": calibrated_shift(0.09),
         "10 points": calibrated_shift(0.10)}
BOUND_OF = {"at the 5-pt bound": 0.05, "at the 9-pt bound": 0.09}
Q2_LEVELS = (0.90, 0.95, 0.98)  # two-sided levels; equivalence = interval inside +/-bound (TOST at (1-level)/2)
MIN_VERDICTS = 50  # conditional coverage is reported only when at least this many runs reach a verdict


def scenario(name, F):
    if name == "none":
        return np.zeros(F)
    if name in SHIFT:
        return np.full(F, SHIFT[name])
    if name == "rare large":
        return np.where(rng.random(F) < 0.10, 0.60, 0.0)
    return rng.normal(0.05, 0.15, F)


def intervals(d):
    F = len(d)
    mean, sd = d.mean(), d.std(ddof=1)
    se = sd / np.sqrt(F)
    out = {}
    for lvl in sorted(set((0.95,) + Q2_LEVELS)):
        tq = stats.t.ppf(0.5 + lvl / 2, F - 1)
        out[("t", lvl)] = (mean - tq * se, mean + tq * se)
    idx = rng.integers(0, F, (a.boot, F))
    bs = d[idx]
    bm = bs.mean(1)
    bse = bs.std(1, ddof=1) / np.sqrt(F)
    with np.errstate(divide="ignore", invalid="ignore"):
        tstar = (bm - mean) / bse
    tstar = tstar[np.isfinite(tstar)]
    for lvl in sorted(set((0.95,) + Q2_LEVELS)):
        q = (1 - lvl) / 2
        out[("percentile", lvl)] = tuple(np.quantile(bm, [q, 1 - q]))
        if se > 0 and len(tstar) > 10:
            hi_t, lo_t = np.quantile(tstar, [1 - q, q])
            out[("bootstrap-t", lvl)] = (mean - hi_t * se, mean - lo_t * se)
        else:
            out[("bootstrap-t", lvl)] = (mean, mean)
    guard = F >= MIN_UNITS and int((d != 0).sum()) >= MIN_DISCORD and sd > 0 and bm.std() > 0
    nz = d[d != 0]
    flips = rng.choice([-1, 1], (2000, len(nz))) @ nz if len(nz) else np.zeros(1)
    p_flip = float((1 + np.sum(np.abs(flips) >= abs(nz.sum()) - 1e-12)) / (1 + len(flips))) if len(nz) else 1.0
    return out, guard, p_flip


def pop_theta(name, n=200_000):
    p = rng.choice(p_emp, n)
    return float(np.mean(np.clip(p + scenario(name, n), 0, 1) - p))


THETA_POP = {sc: pop_theta(sc) for sc in ("none", "at the 5-pt bound", "at the 9-pt bound", "10 points",
                                          "rare large", "heterogeneous")}
for sc, sh in SHIFT.items():
    THETA_POP[sc] = float(np.mean(np.minimum(sh, 1 - p_emp)))  # exact for the calibrated shifts
print("shifts:", {k: round(v, 4) for k, v in SHIFT.items()}, "| population differences:",
      {k: round(v, 4) for k, v in THETA_POP.items()})
rows = []
for wname, sub in windows.items():
    sizes_all = sub.groupby("family_id").n_site_days.sum().values
    F = len(sizes_all)
    for sname, sizes in (("all candidate site-days", sizes_all), ("max 20 per family", np.minimum(sizes_all, 20))):
        for scen in THETA_POP:
            for pairing in ("comonotone", "independent", "countermonotone"):
                for block in (1, 5):
                    rec = {m: dict(cover_r=0, cover_p=0, verdict=0, cover_r_g=0, cover_p_g=0, false_eq=0, rule_pos=0,
                                   **{f"fe_at_bound_{L}": 0 for L in Q2_LEVELS},
                                   **{f"eq{b}_{L}": 0 for b in (5, 9) for L in Q2_LEVELS})
                           for m in ("t", "percentile", "bootstrap-t")}
                    for _ in range(a.reps):
                        p = rng.choice(p_emp, F)
                        q = np.clip(p + scenario(scen, F), 0, 1)
                        theta_r = float(np.mean(q - p))
                        d = np.empty(F)
                        for f in range(F):
                            nb = -(-sizes[f] // block)
                            u = np.repeat(rng.random(nb), block)[:sizes[f]]
                            v = {"comonotone": u, "countermonotone": 1 - u}.get(
                                pairing, np.repeat(rng.random(nb), block)[:sizes[f]])
                            d[f] = (v < q[f]).mean() - (u < p[f]).mean()
                        ints, guard, p_flip = intervals(d)
                        for m in rec:
                            lo, hi = ints[(m, 0.95)]
                            lo90, hi90 = ints[(m, 0.90)]
                            cr, cp = lo <= theta_r <= hi, lo <= THETA_POP[scen] <= hi
                            r = rec[m]
                            r["cover_r"] += cr
                            r["cover_p"] += cp
                            r["verdict"] += guard
                            r["cover_r_g"] += cr and guard
                            r["cover_p_g"] += cp and guard
                            r["false_eq"] += guard and (-BOUND < lo90 and hi90 < BOUND) and abs(THETA_POP[scen]) >= BOUND - 1e-9
                            r["rule_pos"] += guard and (lo > 0 or hi < 0) and p_flip < 0.05
                            for L in Q2_LEVELS:
                                lq, hq = ints[(m, L)]
                                if scen in BOUND_OF:  # true difference exactly at this bound: any "inside" is false
                                    B = BOUND_OF[scen]
                                    r[f"fe_at_bound_{L}"] += guard and (-B < lq and hq < B)
                                for b in (5, 9):  # equivalence shown at all (power when scenario is "none")
                                    r[f"eq{b}_{L}"] += guard and (-b / 100 < lq and hq < b / 100)
                    for m, r in rec.items():
                        v = r["verdict"]
                        rows.append({"season": wname, "families": F, "sizes": sname, "scenario": scen,
                                     "theta_population": round(THETA_POP[scen], 4), "pairing": pairing,
                                     "days_per_shared_block": block, "method": m, "shift": round(SHIFT.get(scen, np.nan), 4),
                                     "coverage95_realized": r["cover_r"] / a.reps,
                                     "coverage95_population": r["cover_p"] / a.reps, "verdict_rate": v / a.reps,
                                     "verdicts": v,
                                     "coverage95_realized_when_verdict": r["cover_r_g"] / v if v >= MIN_VERDICTS else np.nan,
                                     "coverage95_population_when_verdict": r["cover_p_g"] / v if v >= MIN_VERDICTS else np.nan,
                                     "false_equivalence_5pt": r["false_eq"] / a.reps,
                                     "q1_detects_rate": r["rule_pos"] / a.reps,
                                     **{f"false_equiv_at_bound_{L}": r[f"fe_at_bound_{L}"] / a.reps for L in Q2_LEVELS},
                                     **{f"shows_equiv_{b}pt_{L}": r[f"eq{b}_{L}"] / a.reps
                                        for b in (5, 9) for L in Q2_LEVELS}})
res = pd.DataFrame(rows)
res.round(4).to_csv(a.out, index=False)
summ = (res.groupby(["season", "families", "method"])
        .agg(worst_pop_cov=("coverage95_population", "min"), worst_pop_cov_when_verdict=("coverage95_population_when_verdict", "min"),
             worst_realized_cov_when_verdict=("coverage95_realized_when_verdict", "min"),
             mean_verdict_rate=("verdict_rate", "mean"), max_false_equivalence=("false_equivalence_5pt", "max"))
        .round(3).reset_index())
print(summ.to_string(index=False))
nul = res[res.scenario == "none"].groupby("method").q1_detects_rate.max().round(4)
print("\nWorst Q1 false-positive rate under no true difference (t/bootstrap interval + sign-flip rule):")
print(nul.to_string())
print("\nQ2 rule search. Worst false-equivalence rate with the true difference exactly AT the bound "
      "(must be <= 0.05), and how often equivalence is shown when there is no true difference "
      "(mean over independent and countermonotone pairings; comonotone 'none' is identical output and the guard blocks it):")
q2rows = []
for m in ("t", "percentile", "bootstrap-t"):
    for L in Q2_LEVELS:
        for scen, b in (("at the 5-pt bound", 5), ("at the 9-pt bound", 9)):
            fe = res[(res.method == m) & (res.scenario == scen)][f"false_equiv_at_bound_{L}"]
            pw = res[(res.method == m) & (res.scenario == "none") & (res.pairing != "comonotone")][f"shows_equiv_{b}pt_{L}"]
            q2rows.append({"method": m, "level": L, "bound_pts": b, "worst_false_equiv": fe.max(),
                           "mean_false_equiv": fe.mean(), "power_no_difference": pw.mean(), "min_power": pw.min()})
q2 = pd.DataFrame(q2rows).round(3)
q2.to_csv(a.out.replace(".csv", "_q2_rule.csv"), index=False)
print(q2.to_string(index=False))
low = res[(res.method == "t")].nsmallest(4, "coverage95_realized")[
    ["season", "sizes", "scenario", "pairing", "days_per_shared_block", "coverage95_realized",
     "coverage95_realized_when_verdict", "verdict_rate"]]
print("\nLowest t-interval coverage of the realized difference:")
print(low.to_string(index=False))
print(f"\nWrote {a.out}. Assumptions, not AI behavior: see the docstring.")
