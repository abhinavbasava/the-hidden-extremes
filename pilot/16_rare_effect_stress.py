"""Step 16: rare-family stress test of the frozen Q1 and Q2 rules, BEFORE any AI output. v11.

Why: the ChatGPT v10 audit built family-effect mixtures (most families near 0, a
rare 10% with a large effect) whose mean sits exactly at a bound or at zero.
With 23 families, about 9% of samples contain no rare family, and the rules can
then claim equivalence (Q2) or a difference (Q1) that is false. Its script used
noiseless family effects. This one adds what the real study has:
  - the real West family sizes (all months, v10 candidates; F01 alone ~46%)
  - real per-region-day IDW miss rates (2018-2020 comparator data)
  - day-to-day sampling noise inside each family, with AI and IDW misses either
    independent or lined up on the same hard days (comonotone)
  - each family's AI miss rate capped to [0, 1], with the rare effect
    calibrated so the POPULATION mean difference is exactly the target
It runs the frozen functions from bootstrap_lib.py (t interval, sign-flip test,
98% bootstrap-t), behind the same guard as the scorer.

The general lesson is a theorem, not a quirk of these rules: no test of a mean
can hold its error rate over every distribution with that mean (Bahadur and
Savage, 1956), so a finite study can only state the assumption it relies on.
For contrast the script prints the assumption-free Hoeffding bound.

Usage: python 16_rare_effect_stress.py ../episodes/candidate_smoke_episodes_v2.csv comparator_training.csv
"""
import argparse

import numpy as np
import pandas as pd

from bootstrap_lib import bootstrap_t_interval, sign_flip_p, t_interval

ap = argparse.ArgumentParser()
ap.add_argument("episodes")
ap.add_argument("training")
ap.add_argument("--reps", type=int, default=1000)
ap.add_argument("--out", default="rare_effect_stress.csv")
a = ap.parse_args()
rng = np.random.default_rng(20261129)
MIN_UNITS, MIN_DISCORD = 20, 5

ep = pd.read_csv(a.episodes)
ep = ep[ep.eligible & (ep.region == "West")]
sizes = ep.groupby("family_id").n_site_days.sum().values
F = len(sizes)
tr = pd.read_csv(a.training)
w = tr[(tr.region == "West") & tr.smoke_usg]
p_emp = (w.idw < 35.5).groupby(w.region + w.date).mean().values


def theta(common, probs, rare, p_rare):
    """Population mean of clip(p + delta) - p over the real IDW miss rates."""
    t = sum(pr * np.mean(np.clip(p_emp + c, 0, 1) - p_emp) for c, pr in zip(common, probs))
    return t + p_rare * np.mean(np.clip(p_emp + rare, 0, 1) - p_emp)


def calibrate(common, probs, p_rare, target, sign):
    lo, hi = (0.0, 1.0) if sign > 0 else (-1.0, 0.0)
    f = lambda r: theta(common, probs, r, p_rare) - target  # noqa: E731 (monotone in r)
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(lo) * f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


SCEN = []  # (name, kind, bound, common values, their probabilities, rare probability, target mean, rare sign)
for b in (0.05, 0.09):
    for sgn in (1, -1):
        SCEN.append((f"Q2: mean exactly {sgn * b * 100:+.0f} pts, rare 10%", "q2", b, (-0.02, 0.02), (0.45, 0.45),
                     0.10, sgn * b, sgn))
        SCEN.append((f"Q2: mean exactly {sgn * b * 100:+.0f} pts, rare 5%", "q2", b, (-0.02, 0.02), (0.475, 0.475),
                     0.05, sgn * b, sgn))
SCEN.append(("Q1: mean 0, common +4/+6 pts, rare negative 10%", "q1", None, (0.04, 0.06), (0.45, 0.45), 0.10, 0.0, -1))
SCEN.append(("Q1: mean 0, common -4/-6 pts, rare positive 10%", "q1", None, (-0.04, -0.06), (0.45, 0.45), 0.10, 0.0, 1))
SCEN.append(("Q1: mean 0, symmetric heterogeneity (control)", "q1", None, (-0.05, 0.05), (0.5, 0.5), 0.0, 0.0, 1))

rows = []
for name, kind, b, common, probs, p_rare, target, sgn in SCEN:
    r = 0.0 if p_rare == 0 else calibrate(common, probs, p_rare, target, sgn)
    if r is None:
        rows.append({"scenario": name, "note": "target mean not reachable after capping miss rates at 0 and 1"})
        continue
    vals = np.array(list(common) + ([r] if p_rare else []))
    pr = np.array(list(probs) + ([p_rare] if p_rare else []))
    pr = pr / pr.sum()
    for pairing in ("independent", "comonotone"):
        hits = guard_n = no_rare = 0
        for _ in range(a.reps):
            p = rng.choice(p_emp, F)
            k = rng.choice(len(vals), F, p=pr)
            q = np.clip(p + vals[k], 0, 1)
            if p_rare:
                no_rare += int((k != len(vals) - 1).all())
            d = np.empty(F)
            for f in range(F):
                u = rng.random(sizes[f])
                v = u if pairing == "comonotone" else rng.random(sizes[f])
                d[f] = (v < q[f]).mean() - (u < p[f]).mean()
            if not (F >= MIN_UNITS and np.count_nonzero(d) >= MIN_DISCORD and d.std(ddof=1) > 1e-12):
                continue
            guard_n += 1
            if kind == "q2":
                lo, hi = bootstrap_t_interval(d, 0.98, draws=999, seed=int(rng.integers(1 << 30)))
                hits += (-b < lo) and (hi < b)
            else:
                lo, hi = t_interval(d, 0.95)
                if lo > 0 or hi < 0:
                    hits += sign_flip_p(d, draws=2000, seed=int(rng.integers(1 << 30))) < 0.05
        rows.append({"scenario": name, "pairing": pairing, "families": F, "rare_effect": round(r, 4),
                     "population_mean": round(theta(common, probs, r, p_rare) if p_rare else 0.0, 4),
                     "share_samples_with_no_rare_family": no_rare / a.reps if p_rare else np.nan,
                     "verdict_rate": guard_n / a.reps,
                     "false_claim_rate": hits / a.reps,
                     "claim": "equivalence (98% bootstrap-t)" if kind == "q2" else "difference (t + sign-flip)"})
res = pd.DataFrame(rows)
res.to_csv(a.out, index=False)
pd.set_option("display.width", 220)
print(res.round(4).to_string(index=False))
hw = np.sqrt(4 * np.log(2 / 0.05) / (2 * F))
print(f"\nAssumption-free reference: Hoeffding's 95% bound for a mean of {F} values in [-1, 1] is "
      f"+/-{hw:.3f} ({hw * 100:.0f} points). Any interval narrower than that relies on an assumption about "
      f"how effects are spread across families.")
print(f"Wrote {a.out}. Adversarial assumptions, not AI behavior.")
