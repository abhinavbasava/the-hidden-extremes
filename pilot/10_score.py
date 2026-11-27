"""Step 10: validate the run, then score every AI condition and both conventional methods.

Threshold: 35.5 ug/m3, where the 24-hour PM2.5 AQI enters "Unhealthy for
Sensitive Groups" (USG). Days at or above it are USG+ days. They are NOT
"Hazardous", a separate AQI category starting at 225.5. Secondary: 55.5.

PRIMARY OUTCOME (practical): arm_b minus IDW in miss rate on smoke-supported
USG+ days (truth >= 35.5 under a Medium/Heavy HMS plume). Directional
hypothesis (AI misses MORE), two-sided intervals. Two SEPARATE questions,
answered independently (both can be true at once):
  Q1 difference   does the 95% interval exclude 0?  -> "detectably more" / "detectably fewer" / "not detected"
  Q2 equivalence  is the 90% interval inside +/-bound? reported at EACH bound in
                  analysis_plan.json (v8: 5 and 9 points); never a safety claim
The ratio of miss rates (condition / IDW) is printed beside the difference.
"Not detected" is never reported as "AI matches IDW".

PRIMARY POPULATION (v8): the regions and months in analysis_plan.json
(proposed: West, July-October). Primary and key secondary contrasts are
computed on that population; a second, labelled "all regions and months" view
covers everything and is exploratory.
INFERENCE (v9, after the ChatGPT v8 audit): the estimand is the mean over
analysis units of the within-unit paired difference in miss rate. The unit,
the interval method, the guard and any eligibility column come from the frozen
plan, never from the command line. Verdicts use full-precision values.
The guard withholds Q1/Q2 ("DESCRIPTIVE ONLY") when too few units contribute,
too few units show any AI-IDW difference, too many bootstrap draws are empty,
or the spread is zero (a degenerate [x, x] interval). Leave-one-unit-out
estimates flag a verdict that hinges on one unit.
CEILING DIAGNOSTIC (v9, exploratory, input-known): IDW is a positive-weight
average, so it can never exceed its largest neighbor. Misses and false alarms
are reported separately for targets whose neighbors all read below 35.5 and
targets with at least one neighbor at or above it (<out>_ceiling.csv).

KEY SECONDARY: FAIR arm_n_masked - idw (identical information); arm_b -
ctx_reg (AI vs a conventional model with similar information). EXPLORATORY
(labelled as such, no claims without replication): arm_a - idw; environment
effect; identifier effect; INTERACTION (arm_b - arm_n) - (arm_b_masked -
arm_n_masked), i.e. does context help differently when the model knows the
real place and date. Neither the identifier effect nor the interaction proves
memorization; they show reliance on identity, whatever the mechanism.

Weighting: every analysis unit (region x date in the pilot; an adjudicated
smoke-event family in the confirmatory study) counts equally, so one big smoky
period cannot dominate. A site-day (pooled) view of the primary population is
always printed beside it as a sensitivity check; v8's --weighting switch is gone.

Bootstrap: clusters resampled with replacement; every sampled occurrence gets
its own temporary cluster label, so a cluster drawn twice counts twice (v6 lost
this multiplicity and gave intervals that were too narrow; fixed in v7 after the
ChatGPT audit). A runtime check enforces it on every draw.

Validation (refuses to score if any check fails):
  - evaluation manifest: scoring key, analysis plan, comparator predictions,
    inputs and prompts unchanged since they were frozen; the run manifest's
    input and prompt hashes match them
  - every row has a non-missing analysis-unit ID (and eligibility flag, if the
    plan names one)
  - run manifest present; repeats from the manifest; exact key set
  - one provider / requested model / temperature / returned model
  - prompt hashes match; every value re-parses from the raw response
  - no mock rows unless --allow-mock

Per target x condition: AVAILABLE only if >= 2 of the repeats parse; value =
MEDIAN of valid repeats. Unavailable on a USG+ day counts as a miss; on a
below-line day it is reported, never counted as correct.

Also reported: compression slope (OLS slope of log estimate on log truth; < 1
means extremes get squeezed toward ordinary values) and a failure analysis by
severity, neighbor distance, neighbor disagreement and region
(<out>_failures.csv).

Usage: python 10_score.py scoring_key.csv generations.csv prompts.jsonl scores.csv
           [--inputs pilot_inputs.csv] [--comparator comparator_predictions.csv]
           [--allow-mock]
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own folder (works under python -I)
from bootstrap_lib import (cluster_rate, inference_guard, leave_one_out, resample_clusters,  # noqa: E402
                           t_interval, unit_differences)

ap = argparse.ArgumentParser()
ap.add_argument("key")
ap.add_argument("generations")
ap.add_argument("prompts")
ap.add_argument("out")
ap.add_argument("--inputs", default="pilot_inputs.csv")
ap.add_argument("--comparator", default=None)
ap.add_argument("--eval-manifest", default="evaluation_manifest.json")
ap.add_argument("--plan", default="analysis_plan.json")
ap.add_argument("--allow-mock", action="store_true")
a = ap.parse_args()
USG, UNH, B = 35.5, 55.5, 2000


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def reparse(text):
    try:
        v = float(json.loads(re.search(r"\{.*\}", str(text), re.S).group(0))["pm25_ug_m3"])
        return v if math.isfinite(v) and v >= 0 else None
    except Exception:
        return None


# ---------- validation ----------
problems = []
if not os.path.exists(a.eval_manifest):
    sys.exit(f"REFUSED: no evaluation manifest at {a.eval_manifest}")
em = json.load(open(a.eval_manifest))
if em["scoring_key_sha256"] != sha(a.key):
    problems.append("scoring key changed since the evaluation manifest froze it")
if "analysis_plan_sha256" not in em or not os.path.exists(a.plan) or em["analysis_plan_sha256"] != sha(a.plan):
    problems.append("analysis plan missing or changed since it was frozen (run 13_freeze_plan.py before generation)")
if a.comparator and em.get("comparator_predictions_sha256") != sha(a.comparator):
    problems.append("comparator predictions changed since they were frozen")
if em.get("inputs_sha256") != sha(a.inputs):
    problems.append("model inputs changed since the evaluation manifest froze them")
if "prompts_sha256" not in em or em["prompts_sha256"] != sha(a.prompts):
    problems.append("prompts missing from the evaluation manifest or changed since freeze (rerun 13 after 08)")
plan = json.load(open(a.plan)) if os.path.exists(a.plan) else {}
MARGINS = plan.get("equivalence_margins", [])
POP = plan.get("primary_population", {"regions": [], "months": []})
INF = plan.get("inference", {})
UNIT = INF.get("analysis_unit", "cluster")
METHOD = INF.get("primary_method", "percentile_bootstrap")
GUARD = INF.get("guard", {"min_units": 20, "min_discordant_units": 5, "max_share_empty_bootstrap_draws": 0.05})
ELIG = POP.get("eligibility_column")
key = pd.read_csv(a.key)
if UNIT not in key or key[UNIT].isna().any() or (key[UNIT].astype(str).str.strip() == "").any():
    problems.append(f"analysis unit '{UNIT}' missing or blank for some targets in the scoring key")
if ELIG and (ELIG not in key or not key[ELIG].isin([True, False]).all()):
    problems.append(f"eligibility column '{ELIG}' missing or not boolean in the scoring key")
gen = pd.read_csv(a.generations)
prm = pd.DataFrame([json.loads(x) for x in open(a.prompts)])
mpath = a.generations + ".manifest.json"
if not os.path.exists(mpath):
    sys.exit(f"REFUSED: no run manifest at {mpath}")
man = json.load(open(mpath))
cols = ["target_id", "generation_condition", "repeat"]
expected = {(t, c, r) for t, c in zip(prm.target_id, prm.generation_condition)
            for r in range(1, man["repeats"] + 1)}
got = list(gen[cols].itertuples(index=False, name=None))
if len(got) != len(set(got)):
    problems.append("duplicate target x condition x repeat rows")
if set(got) != expected:
    problems.append(f"key set mismatch: {len(expected - set(got))} missing, {len(set(got) - expected)} unexpected")
if set(key.target_id) != set(prm.target_id):
    problems.append("scoring key targets differ from prompt targets")
for mk, frozen in [("prompts_sha256", em.get("prompts_sha256")), ("inputs_sha256", em.get("inputs_sha256"))]:
    if man.get(mk) != frozen:
        problems.append(f"run manifest {mk} does not match the frozen evaluation manifest")
for col, mk in [("provider", "provider"), ("requested_model", "model"), ("temperature", "temperature")]:
    if gen[col].nunique() != 1 or gen[col].iloc[0] != man[mk]:
        problems.append(f"{col} differs from the manifest or varies across rows")
if gen.returned_model.nunique() != 1:
    problems.append(f"more than one returned model: {gen.returned_model.unique().tolist()}")
h = gen.merge(prm[["target_id", "generation_condition", "prompt_sha256"]],
              on=["target_id", "generation_condition"], how="left", suffixes=("", "_expected"))
if (h.prompt_sha256 != h.prompt_sha256_expected).any():
    problems.append("prompt hashes do not match prompts.jsonl")
rp = gen.raw_response.map(reparse)
bad = (rp.notna() != gen.parse_ok) | (gen.parse_ok & ~np.isclose(rp.fillna(-1), gen.ai_pm25_ug_m3.fillna(-1)))
if bad.any():
    problems.append(f"{int(bad.sum())} rows where the stored value disagrees with the raw response")
if gen.is_mock.any() and not a.allow_mock:
    problems.append("mock rows present (use --allow-mock only to test code)")
if problems:
    sys.exit("REFUSED:\n  " + "\n  ".join(problems))
if gen.is_mock.any():
    print("WARNING: MOCK RUN. These numbers test the code, not any AI model.\n")
gen["ai_pm25_ug_m3"] = rp


# ---------- assemble one value per target x method ----------
def collapse(g):
    v = g.ai_pm25_ug_m3.dropna()
    return v.median() if len(v) >= 2 else np.nan


est = gen.groupby(["target_id", "generation_condition"]).apply(collapse, include_groups=False).unstack()
spread = gen.dropna(subset=["ai_pm25_ug_m3"]).groupby(["generation_condition", "target_id"]).ai_pm25_ug_m3.std()
df = key.set_index("target_id").join(est).rename(columns={"baseline_idw": "idw"})
if a.comparator:
    df = df.join(pd.read_csv(a.comparator).set_index("target_id")[["ctx_reg"]])
inp = pd.read_csv(a.inputs).set_index("target_id")
nb_vals = inp.context_json.map(lambda s: [n["pm25"] for n in json.loads(s)["neighbors"]])
df["neighbor_cv"] = nb_vals.map(lambda v: float(np.std(v) / np.mean(v)) if np.mean(v) > 0 else 0.0)
df["region"] = inp.region
df["month"] = pd.to_datetime(inp.date).dt.month
df["max_neighbor"] = nb_vals.map(max)
df = df.reset_index()
df["pilot_cluster"] = df["cluster"] if "cluster" in df else np.nan
df["cluster"] = df[UNIT].astype(str)  # every rate and resample below uses the plan's unit
df["smoke"] = df.hms_plume.isin(["Medium", "Heavy"])
order = ["arm_a", "arm_n", "arm_n_masked", "arm_b", "arm_b_masked", "ctx_reg", "idw"]
conds = [c for c in order if c in df]


def wrate(d, mask, x, w="unit"):
    """Rate of x among rows in mask; unit weighting averages per-unit rates."""
    if not mask.any():
        return np.nan
    if w == "pooled":
        return float(x[mask].mean())
    return cluster_rate(d, mask, x)


def metrics(d, c, w="unit"):
    v, t = d[c], d.truth_pm25
    usg, low, unh = t >= USG, t < USG, t >= UNH
    flag, avail = (v >= USG).astype(float), v.notna()
    ok = avail & (t > 0)
    lv, lt = np.log1p(v[ok]), np.log1p(t[ok])
    slope = float(np.polyfit(lt, lv, 1)[0]) if ok.sum() >= 5 and lt.std() > 0 else np.nan
    return {"coverage": float(avail.mean()),
            "miss_usg": 1 - wrate(d, usg, flag, w),
            "miss_usg_smoke": 1 - wrate(d, usg & d.smoke, flag, w),
            "miss_usg_available": 1 - wrate(d, usg & avail, flag, w),
            "false_alarm": wrate(d, low & avail, flag, w),
            "unavailable_on_low_days": int((low & ~avail).sum()),
            "miss_unhealthy": 1 - wrate(d, unh, (v >= UNH).astype(float), w),
            "median_ratio_usg": float((v / t)[usg & avail].median()) if (usg & avail).any() else np.nan,
            "compression_slope": slope,
            "mae": wrate(d, avail, (v - t).abs(), w)}


CONTRASTS = {
    "PRIMARY arm_b - idw": [(1, "arm_b"), (-1, "idw")],
    "KEY FAIR arm_n_masked - idw": [(1, "arm_n_masked"), (-1, "idw")],
    "KEY arm_b - ctx_reg": [(1, "arm_b"), (-1, "ctx_reg")],
    "exploratory: ctx_reg - idw": [(1, "ctx_reg"), (-1, "idw")],
    "exploratory: arm_a - idw": [(1, "arm_a"), (-1, "idw")],
    "exploratory: environment effect": [(.5, "arm_b"), (-.5, "arm_n"), (.5, "arm_b_masked"), (-.5, "arm_n_masked")],
    "exploratory: identifier effect": [(.5, "arm_b"), (-.5, "arm_b_masked"), (.5, "arm_n"), (-.5, "arm_n_masked")],
    "exploratory: INTERACTION": [(1, "arm_b"), (-1, "arm_n"), (-1, "arm_b_masked"), (1, "arm_n_masked")],
}
skipped = [k for k, v in CONTRASTS.items() if not all(c in conds for _, c in v)]
CONTRASTS = {k: v for k, v in CONTRASTS.items() if k not in skipped}
if any(k.startswith("KEY") for k in skipped):
    print(f"WARNING: key secondary contrast(s) not computed: {[k for k in skipped if k.startswith('KEY')]}"
          " (pass --comparator for arm_b - ctx_reg)\n")
DIFF_METRICS = ["miss_usg_smoke", "miss_usg", "false_alarm", "mae", "compression_slope"]


def contrast(ms, terms, k):
    return sum(w * ms[c][k] for w, c in terms)


PRIM = "PRIMARY arm_b - idw"


def score_view(d, label, w="unit"):
    """Point estimates and unit-bootstrap intervals for one population."""
    rng = np.random.default_rng(2026)
    groups = {k: g for k, g in d.groupby("cluster")}
    clusters = list(groups)
    boot = []
    for _ in range(B):
        s = resample_clusters(groups, clusters, rng)
        ms = {c: metrics(s, c, w) for c in conds}
        row = {(c, k): v for c in conds for k, v in ms[c].items()}
        for name, terms in CONTRASTS.items():
            for k in DIFF_METRICS:
                row[(name, k)] = contrast(ms, terms, k)
        boot.append(row)
    boot = pd.DataFrame(boot)
    point = {c: metrics(d, c, w) for c in conds}
    rows = []
    for c in conds:
        for k, v in point[c].items():
            lo, hi = (np.nan, np.nan) if k == "unavailable_on_low_days" else np.nanpercentile(boot[(c, k)], [2.5, 97.5])
            rows.append({"population": label, "comparison": c, "metric": k, "estimate": v,
                         "ci95_low": lo, "ci95_high": hi})
    for name, terms in CONTRASTS.items():
        for k in DIFF_METRICS:
            b = boot[(name, k)]
            lo, hi = np.nanpercentile(b, [2.5, 97.5])
            lo90, hi90 = np.nanpercentile(b, [5, 95])
            rows.append({"population": label, "comparison": name, "metric": k, "estimate": contrast(point, terms, k),
                         "ci95_low": lo, "ci95_high": hi, "ci90_low": lo90, "ci90_high": hi90})
    den = boot[("idw", "miss_usg_smoke")]
    ratio_b = (boot[("arm_b", "miss_usg_smoke")] / den).where(den > 0)
    undefined = float(ratio_b.isna().mean())
    ratio_pt = point["arm_b"]["miss_usg_smoke"] / point["idw"]["miss_usg_smoke"] if point["idw"]["miss_usg_smoke"] else np.nan
    rlo, rhi = (np.nanpercentile(ratio_b, [2.5, 97.5]) if undefined < 0.05 else (np.nan, np.nan))
    rows.append({"population": label, "comparison": "ratio arm_b / idw (descriptive)", "metric": "miss_usg_smoke",
                 "estimate": ratio_pt, "ci95_low": rlo, "ci95_high": rhi, "undefined_draws": undefined})
    return rows, boot, len(clusters)


eligible = df.region.isin(POP["regions"]) & df.month.isin(POP["months"])
if ELIG:
    eligible &= df[ELIG].astype(bool)
dprim = df[eligible]
rows_p, boot_p, n_cl_p = score_view(dprim, "primary")
rows_s, _, _ = score_view(dprim, "primary, site-day weighted (sensitivity)", "pooled")
rows_a, _, n_cl_a = score_view(df, "all regions and months (exploratory)")
full = pd.DataFrame(rows_p + rows_s + rows_a)  # full precision: every verdict below reads this
full.round(3).to_csv(a.out, index=False)
out = full.round(3)

# ---------- verdict (primary population, full precision) ----------
pm = (dprim.truth_pm25 >= USG) & dprim.smoke
miss_b = 1 - (dprim.arm_b >= USG).astype(float) if "arm_b" in dprim else None
miss_i = 1 - (dprim.idw >= USG).astype(float)
d_u = unit_differences(dprim, pm, miss_b, miss_i) if miss_b is not None else pd.Series(dtype=float)
boot_prim = boot_p[(PRIM, "miss_usg_smoke")].values
pr = full[(full.population == "primary") & (full.comparison == PRIM) & (full.metric == "miss_usg_smoke")].iloc[0]
t95, t90 = t_interval(d_u.values, 0.95), t_interval(d_u.values, 0.90)
ints = {"unit_t": (t95, t90), "percentile_bootstrap": ((pr.ci95_low, pr.ci95_high), (pr.ci90_low, pr.ci90_high))}
(lo, hi), (lo90, hi90) = ints[METHOD]
ok, why = inference_guard(d_u.values, boot_prim, GUARD["min_units"], GUARD["min_discordant_units"],
                          GUARD["max_share_empty_bootstrap_draws"])


def q1_of(l, h):
    return ("detectably MORE misses than IDW" if l > 0 else "detectably FEWER misses than IDW" if h < 0
            else "no difference detected (not proof of equality)")


if not ok:
    verdict = "DESCRIPTIVE ONLY: " + "; ".join(why) + ". Q1/Q2 not stated."
    if len(d_u) and (d_u == 0).all():
        n_days = int(pm.sum())
        verdict += (f" Observation: AI and IDW made the same call on all {n_days} smoke-supported USG+ days"
                    f" ({len(d_u)} units); report that as a descriptive finding.")
else:
    q2 = "; ".join(f"within +/-{m * 100:.0f} points: {'yes' if -m < lo90 and hi90 < m else 'not shown'}"
                   for m in MARGINS)
    verdict = f"Q1 difference: {q1_of(lo, hi)} | Q2 equivalence (90% interval) {q2} | method: {METHOD}"
    vals = d_u.values
    flips = [q1_of(*t_interval(np.delete(vals, i), 0.95)) != q1_of(*t95) for i in range(len(vals))]
    if any(flips):
        verdict += f" | FRAGILE: dropping one of {sum(flips)} unit(s) changes Q1 (t interval)"
infl = leave_one_out(d_u.values)
inference_rows = [{"population": "primary", "comparison": PRIM, "metric": "miss_usg_smoke",
                   "estimate": float(d_u.mean()) if len(d_u) else np.nan, "units": len(d_u),
                   "discordant_units": int((d_u != 0).sum()), "t_ci95": t95, "t_ci90": t90,
                   "bootstrap_ci95": (pr.ci95_low, pr.ci95_high), "bootstrap_ci90": (pr.ci90_low, pr.ci90_high),
                   "loo_min": float(infl.min()) if len(infl) else np.nan,
                   "loo_max": float(infl.max()) if len(infl) else np.nan, "primary_method": METHOD,
                   "guard_ok": ok, "guard_reasons": " | ".join(why)}]
for wname, months in POP.get("season_sensitivities", {}).items():  # point estimate + unit t interval
    sub = dprim[dprim.month.isin(months)]
    psub = (sub.truth_pm25 >= USG) & sub.smoke
    du = unit_differences(sub, psub, 1 - (sub.arm_b >= USG).astype(float), 1 - (sub.idw >= USG).astype(float))
    inference_rows.append({"population": f"primary, {wname} only (season sensitivity)", "comparison": PRIM,
                           "metric": "miss_usg_smoke", "estimate": float(du.mean()) if len(du) else np.nan,
                           "units": len(du), "discordant_units": int((du != 0).sum()),
                           "t_ci95": t_interval(du.values, 0.95), "t_ci90": t_interval(du.values, 0.90),
                           "primary_method": "unit_t (sensitivity)"})
flat = []
for r in inference_rows:
    f = {}
    for k, v in r.items():
        if isinstance(v, tuple):
            f[k + "_low"], f[k + "_high"] = float(v[0]), float(v[1])
        else:
            f[k] = v
    flat.append(f)
pd.DataFrame(flat).to_csv(a.out.replace(".csv", "_inference.csv"), index=False)

# ---------- ceiling diagnostic (exploratory, input-known strata) ----------
ceil_rows = []
dprim_low = dprim.truth_pm25 < USG
for stratum, smask in (("all neighbors below 35.5", dprim.max_neighbor < USG),
                       ("a neighbor at or above 35.5", dprim.max_neighbor >= USG)):
    for c in conds:
        flag = dprim[c] >= USG
        hi_m, lo_m = pm & smask, dprim_low & smask
        ceil_rows.append({"stratum": stratum, "method": c, "smoke_usg_days": int(hi_m.sum()),
                          "flagged_usg": int((flag & hi_m).sum()), "below_line_days": int(lo_m.sum()),
                          "false_alarms": int((flag & lo_m).sum())})
ceil = pd.DataFrame(ceil_rows)
ceil.to_csv(a.out.replace(".csv", "_ceiling.csv"), index=False)

# ---------- failure analysis ----------
fa = []
bins = {
    "severity": pd.cut(df.truth_pm25, [USG, 55.5, 125.5, np.inf], right=False,
                       labels=["USG 35.5-55.4", "Unhealthy 55.5-125.4", "Very unhealthy+ 125.5+"]),
    "nearest neighbor": pd.cut(df.nearest_neighbor_km, [0, 30, 60, np.inf], labels=["<30 km", "30-60 km", ">60 km"]),
    "neighbor disagreement": pd.qcut(df.neighbor_cv, 2, labels=["low CV", "high CV"]),
    "region": df.region,
}
usg = df.truth_pm25 >= USG
for factor, b in bins.items():
    for level in b.dropna().unique():
        m = usg & (b == level)
        if not m.any():
            continue
        for c in conds:
            v, t = df.loc[m, c], df.loc[m, "truth_pm25"]
            fa.append({"factor": factor, "level": str(level), "method": c, "n_usg_days": int(m.sum()),
                       "miss_rate": float((v.fillna(-1) < USG).mean()), "median_ratio": float((v / t).median())})
pd.DataFrame(fa).round(3).to_csv(a.out.replace(".csv", "_failures.csv"), index=False)

n_usg = int(usg.sum())
print(f"unit: {UNIT} (equal weight) | all: {n_usg} USG+ / {len(df) - n_usg} below-line site-days, {n_cl_a} units | "
      f"primary population {POP['regions']} months {POP['months']}"
      + (f" eligible={ELIG}" if ELIG else "") + f": {len(dprim)} site-days, {n_cl_p} units, "
      f"{int(pm.sum())} smoke-supported USG+ in {len(d_u)} units\n")
op = out[out.population == "primary"]
print("PRIMARY POPULATION")
print(op[op.comparison.isin(conds)].pivot(index="metric", columns="comparison", values="estimate")[conds].to_string())
print("\nContrasts (negative miss = fewer misses than the comparison):")
for pop in out.population.unique():
    d = out[(out.population == pop) & ~out.comparison.isin(conds)
            & out.metric.isin(["miss_usg_smoke", "false_alarm", "compression_slope"])]
    print(f"\n[{pop}]")
    print(d.assign(ci95=d.apply(lambda r: f"[{r.ci95_low}, {r.ci95_high}]", axis=1))[
        ["comparison", "metric", "estimate", "ci95"]].to_string(index=False))
ir = inference_rows[0]
print(f"\nPrimary estimand, full precision: {ir['estimate']:.4f} over {ir['units']} units "
      f"({ir['discordant_units']} with any AI-IDW difference); t 95% [{t95[0]:.4f}, {t95[1]:.4f}], "
      f"bootstrap 95% [{pr.ci95_low:.4f}, {pr.ci95_high:.4f}]; leave-one-unit-out range "
      f"[{ir['loo_min']:.4f}, {ir['loo_max']:.4f}]")
print("\nCeiling diagnostic (counts; IDW cannot flag a day whose neighbors all read below 35.5):")
print(ceil.to_string(index=False))
print(f"\nPRIMARY VERDICT: {verdict}")
print("\nRun-to-run SD of AI values (median across targets):")
print(spread.groupby(level=0).median().round(2).to_string())
