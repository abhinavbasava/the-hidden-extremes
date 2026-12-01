"""Step 16: rare-family stress test of the frozen Q1 and Q2 rules, BEFORE any AI output. v12.

Why (ChatGPT v10 audit): with about 22 families, a rare family with a large effect
can be absent from the sample, and the rules can then claim a difference (Q1) or
equivalence (Q2) that is false. This script measures how often, under stated
adversarial effect mixtures whose POPULATION mean sits exactly at zero (Q1) or at
an equivalence bound (Q2). It runs the frozen functions from bootstrap_lib.py
(t interval, sign-flip test, 98% bootstrap-t) behind the scorer's guard.

v12 changes (ChatGPT v11 audit, each verified):
  - real sampled structure. --sample takes the sampler's output (SIZING_sample.csv
    now, the PRIVATE sample after adjudication). Each simulated family copies one
    real family's sampled smoke-supported USG+ rows: their design weights and
    their real IDW outcomes (IDW comes from neighbor readings; no AI output exists).
    Families are drawn with replacement from the real ones, so the simulation
    targets GENERALIZATION to a population of fire seasons, not the fixed frame.
    (v11 used pre-eligibility candidate sizes and unweighted day counts.)
  - the symmetric control is calibrated to a population mean of exactly 0 after
    capping (v11's sat at -0.24 points)
  - risk-dependent effects: besides effects drawn independently of risk, the rare
    effect can fall where it has room (an adverse effect where IDW usually
    detects, a beneficial one where IDW usually misses), either with probability
    proportional to that room ("risk-dependent") or entirely in the families with
    the most room ("concentrated", the most adversarial structure). Some v11
    scenarios were "unreachable" only because effects were independent of risk.
    A scenario that stays unreachable even when concentrated is impossible on a
    bounded scale: a rare share s of families can move the mean by at most s x
    their room, whatever the model.
Effect model: delta_f is a family's change in miss probability per day.
  row-linked   AI miss probability on day i = clip(m_i + delta_f, 0, 1), m_i = IDW's
               real outcome that day (AI errors line up with IDW's)
  independent  AI miss probability = clip(p_f + delta_f, 0, 1) on every day of the
               family, p_f = the family's weighted IDW miss share
The population mean of each scenario is computed exactly under that structure and
the rare effect is solved for by bisection.

What the theory says (v12 correction of our own v11 text): Bahadur and Savage
(1956) proved that no test of a mean holds its level for every distribution with
UNBOUNDED support. Family differences in miss rates lie in [-1, 1], so
distribution-free intervals do exist (Hoeffding 1963; Romano and Wolf 2000;
Waudby-Smith and Ramdas 2024). They need only independent families, and with ~22
families they are wide; Hoeffding's +/-58-point half-width printed below is a
conservative sufficient width, not a necessary one. The frozen t rule is far
narrower because it assumes rare extreme families do not dominate; this script
shows what that assumption costs when it fails.

Usage: python 16_rare_effect_stress.py --sample 200km=<SIZING_sample.csv> [--sample 150km=<...>]
           [--structure-out stress_family_structure.csv] [--reps 1000]
       python 16_rare_effect_stress.py --structure stress_family_structure.csv   (rerun from the saved table)
"""
import argparse

import numpy as np
import pandas as pd

from bootstrap_lib import bootstrap_t_interval, hoeffding_interval, sign_flip_p, t_interval

ap = argparse.ArgumentParser()
ap.add_argument("--sample", action="append", default=[], help="label=path to a sampler output")
ap.add_argument("--structure", default=None, help="saved per-row table (label, family, weight, idw_miss)")
ap.add_argument("--structure-out", default="stress_family_structure.csv")
ap.add_argument("--reps", type=int, default=1000)
ap.add_argument("--out", default="rare_effect_stress.csv")
a = ap.parse_args()
rng = np.random.default_rng(20261129)
MIN_UNITS, MIN_DISCORD, USG = 20, 5, 35.5

# ---------- the sampled structure: weights and real IDW outcomes, no reference values kept ----------
if a.structure:
    st = pd.read_csv(a.structure)
else:
    parts = []
    for spec in a.sample:
        label, path = spec.split("=", 1)
        s = pd.read_csv(path)
        s = s[s.high & (s.hms_density >= 2) & s.eligible_row]
        parts.append(pd.DataFrame({"label": label, "family": pd.factorize(s.family_id)[0],
                                   "weight": s.design_weight.round(6), "idw_miss": (s.idw < USG).astype(int)}))
    st = pd.concat(parts, ignore_index=True)
    st.to_csv(a.structure_out, index=False)  # labels, weights, IDW outcomes: no site, date or PM2.5 value


def families(sub):
    out = []
    for _, g in sub.groupby("family"):
        w, m = g.weight.values, g.idw_miss.values.astype(float)
        out.append((w, m, float(np.sum(w * m) / np.sum(w))))
    return out


def theta_f(fam, delta, pairing):
    w, m, p = fam
    q = np.clip(m + delta, 0, 1) if pairing == "row-linked" else np.clip(p + delta, 0, 1) + 0 * m
    return float(np.sum(w * (q - m)) / np.sum(w))


def assign_probs(fams, probs, p_rare, sign, assignment):
    """Per family: probabilities of [common..., rare]."""
    out = []
    room = np.array([(1 - f[2]) if sign > 0 else f[2] for f in fams])
    conc = np.zeros(len(fams))
    if assignment == "concentrated":  # the rare effect sits in the families with the most room, nowhere else
        mass = p_rare * len(fams)
        for k in np.argsort(-room, kind="stable"):
            conc[k] = min(1.0, mass)
            mass -= conc[k]
            if mass <= 0:
                break
    for k, f in enumerate(fams):
        if assignment == "independent of risk" or p_rare == 0:
            pr = p_rare
        elif assignment == "concentrated":
            pr = conc[k]
        else:
            pr = min(1.0, p_rare * room[k] / room.mean()) if room.mean() > 0 else p_rare
        c = np.array(probs, dtype=float)
        c = (1 - pr) * c / c.sum() if c.sum() > 0 else c
        out.append(np.append(c, pr))
    return np.array(out)


def theta(fams, common, probs, rare, p_rare, sign, pairing, assignment):
    P = assign_probs(fams, probs, p_rare, sign, assignment)
    vals = list(common) + [rare]
    return float(np.mean([sum(P[k][j] * theta_f(f, v, pairing) for j, v in enumerate(vals))
                          for k, f in enumerate(fams)]))


def calibrate(fams, common, probs, p_rare, target, sign, pairing, assignment):
    lo, hi = (0.0, 1.0) if sign > 0 else (-1.0, 0.0)
    f = lambda r: theta(fams, common, probs, r, p_rare, sign, pairing, assignment) - target  # noqa: E731
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(lo) * f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


# (name, kind, bound, common values, their probabilities, rare probability, target mean, rare sign)
SCEN = []
for b in (0.05, 0.09):
    for sgn in (1, -1):
        for pr_ in (0.10, 0.05):
            SCEN.append((f"Q2: mean exactly {sgn * b * 100:+.0f} pts, rare {pr_:.0%}", "q2", b, (-0.02, 0.02),
                         ((1 - pr_) / 2, (1 - pr_) / 2), pr_, sgn * b, sgn))
SCEN.append(("Q1: mean 0, common +4/+6 pts, rare negative 10%", "q1", None, (0.04, 0.06), (0.45, 0.45), 0.10, 0.0, -1))
SCEN.append(("Q1: mean 0, common -4/-6 pts, rare positive 10%", "q1", None, (-0.04, -0.06), (0.45, 0.45), 0.10, 0.0, 1))
# control: half the families at -5 points, half at a positive value solved so the mean is exactly 0
SCEN.append(("Q1: mean 0, two-point heterogeneity, half and half (control)", "q1", None, (-0.05,), (0.5,), 0.5, 0.0, 1))

rows = []
for label, sub in st.groupby("label", sort=False):
    fams = families(sub)
    F = len(fams)
    nrows = int(len(sub))
    print(f"[{label}] {F} families with sampled smoke-supported USG+ rows ({nrows} rows; weights "
          f"{sub.weight.min():.2f}-{sub.weight.max():.2f}; IDW misses {sub.idw_miss.mean():.0%} of rows)")
    hi_h = hoeffding_interval(np.zeros(F), 0.95)[1]
    print(f"  distribution-free reference (independent families): Hoeffding 95% half-width for {F} independent family differences in "
          f"[-1, 1] is +/-{hi_h:.3f} ({hi_h * 100:.0f} points); conservative, not a necessary width")
    if F < MIN_UNITS:
        rows.append({"sample": label, "scenario": "all", "families": F, "verdict_rate": 0.0, "false_claim_rate": 0.0,
                     "note": f"{F} families < the guard's {MIN_UNITS}: every Q1 and Q2 verdict is blocked"})
        print(f"  {F} families is below the guard's {MIN_UNITS}: every Q1 and Q2 verdict is blocked at this radius")
        continue
    for name, kind, b, common, probs, p_rare, target, sgn in SCEN:
        for assignment in ("independent of risk", "risk-dependent", "concentrated"):
            if "control" in name and assignment != "independent of risk":
                continue
            for pairing in ("independent", "row-linked"):
                base = {"sample": label, "scenario": name, "effect_assignment": assignment, "pairing": pairing,
                        "families": F}
                r = calibrate(fams, common, probs, p_rare, target, sgn, pairing, assignment)
                if r is None:
                    rows.append({**base, "note": "target mean not reachable under this effect structure"})
                    continue
                vals = np.array(list(common) + [r])
                P = assign_probs(fams, probs, p_rare, sgn, assignment)
                hits = guard_n = no_rare = benefit = 0
                for _ in range(a.reps):
                    idx = rng.integers(0, F, F)
                    cls = np.array([rng.choice(len(vals), p=P[i]) for i in idx])
                    if "control" not in name:
                        no_rare += int((cls != len(vals) - 1).all())
                    d = np.empty(F)
                    for j, (i, c) in enumerate(zip(idx, cls)):
                        w, m, p = fams[i]
                        q = np.clip(m + vals[c], 0, 1) if pairing == "row-linked" else np.clip(p + vals[c], 0, 1)
                        ai = (rng.random(len(m)) < q).astype(float)
                        d[j] = np.sum(w * (ai - m)) / np.sum(w)
                    if not (F >= MIN_UNITS and np.count_nonzero(np.abs(d) > 1e-12) >= MIN_DISCORD
                            and d.std(ddof=1) > 1e-12):
                        continue
                    guard_n += 1
                    if kind == "q2":
                        lo, hi = bootstrap_t_interval(d, 0.98, draws=999, seed=int(rng.integers(1 << 30)))
                        hits += (-b < lo) and (hi < b)
                    else:
                        lo, hi = t_interval(d, 0.95)
                        if lo > 0 or hi < 0:
                            claim = sign_flip_p(d, draws=2000, seed=int(rng.integers(1 << 30))) < 0.05
                            hits += claim
                            benefit += claim and hi < 0  # a false claim that AI misses FEWER days
                rows.append({**base, "rare_effect": round(r, 4),
                             "population_mean": round(theta(fams, common, probs, r, p_rare, sgn, pairing,
                                                            assignment), 6),
                             "realized_rare_share": round(float(P[:, -1].mean()), 4),
                             "share_samples_with_no_rare_family": no_rare / a.reps if "control" not in name else np.nan,
                             "verdict_rate": guard_n / a.reps, "false_claim_rate": hits / a.reps,
                             "false_claim_ai_fewer_misses": benefit / a.reps if kind == "q1" else np.nan,
                             "claim": "equivalence (98% bootstrap-t)" if kind == "q2" else "difference (t + sign-flip)"})
res = pd.DataFrame(rows)
res.to_csv(a.out, index=False)
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 60)
show = ["sample", "scenario", "effect_assignment", "pairing", "rare_effect", "population_mean",
        "share_samples_with_no_rare_family", "verdict_rate", "false_claim_rate", "false_claim_ai_fewer_misses", "note"]
print(res.reindex(columns=show).to_string(index=False))
print(f"\nWrote {a.out}. Adversarial effect mixtures, not AI behavior.")
