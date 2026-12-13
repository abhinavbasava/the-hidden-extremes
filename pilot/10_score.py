"""Step 10: validate the run, then score every AI condition and both conventional methods.

Threshold: 35.5 ug/m3 is the 24-hour PM2.5 AQI concentration breakpoint associated with the start of
"Unhealthy for Sensitive Groups". Because the study's primary reference is a median across POC-level site-day
summaries, outcomes are called 35.5-threshold-high site-days, NOT official EPA AQI-category days. This is not
the "Hazardous" category, which begins at 225.5. Secondary threshold: 55.5.

PRIMARY OUTCOME (finite frame): arm_b minus IDW in the family-weighted miss rate on smoke-supported
35.5-threshold-high site-days. The known-frame estimator subtracts the exact frame IDW miss rate from the design-weighted AI
miss-rate estimate. Its bound covers the design-based high-day sampling component only, conditional on the
selected reference values and realized outputs. It is not a significance test or a claim about future fires.
The primary AI site-day estimate is the median of three repeats when at least two parse; fewer than two is
unavailable. Single-repeat estimates and repeat-straddle share describe generation variability. Measurement,
episode-adjudication, generation, selection and external-generalization uncertainties remain.

Q1 is a generalization diagnostic: the 95% unit t interval must exclude 0 AND the sign-flip p must be < 0.05.
Its nominal error rate depends on the family-difference assumptions in analysis_plan.json; it is not the
finite-frame primary decision. Q2 is a DESCRIPTIVE SENSITIVITY ONLY: the 98% studentized bootstrap interval is
compared with +/-5 and +/-9 points; no equivalence or safety claim. The ratio of miss rates (condition / IDW)
is printed beside the difference. "Not detected" is never reported as "AI matches IDW".

PRIMARY POPULATION: the regions, months and eligibility column in
analysis_plan.json (proposed in v9: West, adjudicated wildfire smoke, all months). Primary and key secondary contrasts are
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

KEY SECONDARY: FAIR arm_n_masked - idw (same neighbor values and distances supplied to both methods).
EXPLORATORY: arm_b - ctx_reg is an unequal-information AI vs regression contrast; the regression lacks wind
 direction and neighbor bearings.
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
MEDIAN of valid repeats. Unavailable on a 35.5-threshold-high day counts as a miss; on a
below-line day it is reported, never counted as correct.

Also reported: compression slope (OLS slope of log estimate on log truth; < 1
means extremes get squeezed toward ordinary values) and a failure analysis by
severity, neighbor distance, neighbor disagreement and region
(<out>_failures.csv). v18.3: an extreme-value calibration table by the official 2024 EPA AQI
category of the reference (<out>_calibration.csv): signed and absolute error, median ratio and the
share of answers that land in a lower, the same or a higher category; descriptive only.

Usage: python 10_score.py scoring_key.csv generations.csv prompts.jsonl scores.csv
           [--inputs pilot_inputs.csv] [--comparator comparator_predictions.csv]
           [--allow-mock] [--accept-estimator-deviation] [--truth-classes target_only_site_day_classes.csv.gz]

v15 (ChatGPT v14 audit): if the plan approves the known-frame estimator and it fails its integrity checks,
the scorer STOPS (v14 fell back to the paired estimator with a printed note). --accept-estimator-deviation
reports the paired estimator instead, labeled PROTOCOL DEVIATION in the verdict and the inference table.
Exports name the estimator they describe: frame_* fields describe the estimator USED; paired_frame_* and
known_frame_* fields always describe those two estimators. --truth-classes (the narrow site/date/classes output from 21_truth_instrument_audit.py)
adds a target-only descriptive sensitivity without site-days whose target truth rests on a T640-only POC set.
It does NOT audit or adjust the neighbor inputs; the separate v16.1 neighbor sensitivity is aggregate-only unless
AI prompts and outputs are regenerated under the changed neighbor network.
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
from aggregate_lib import MIN_VALID_REPEATS, frozen_run_problems, repeat_estimate  # noqa: E402  (shared with the exporter)
from aggregate_lib import reparse as _shared_reparse  # noqa: E402
from bootstrap_lib import (bootstrap_t_interval, cluster_rate, clustered_mean_interval,  # noqa: E402
                           finite_frame_interval, frame_hoeffding_halfwidth, hoeffding_interval, inference_guard, leave_one_out, resample_clusters, sign_flip_p,
                           t_interval, tipping_point, unit_differences, known_frame_estimate, known_frame_problems,
                           choose_frame_estimator)

ap = argparse.ArgumentParser()
ap.add_argument("key")
ap.add_argument("generations")
ap.add_argument("prompts")
ap.add_argument("out")
ap.add_argument("--inputs", default="pilot_inputs.csv")
ap.add_argument("--comparator", default=None)
ap.add_argument("--detector", default=None, help="v12: frozen detector_predictions.csv (secondary, flags only)")
ap.add_argument("--eval-manifest", default="evaluation_manifest.json")
ap.add_argument("--plan", default="analysis_plan.json")
ap.add_argument("--allow-mock", action="store_true")
ap.add_argument("--accept-estimator-deviation", action="store_true",
                help="v15: if the approved known-frame estimator fails, report the paired one as a PROTOCOL DEVIATION")
ap.add_argument("--truth-classes", default=None,
                help="v16.1: site,date,classes,n_poc lookup; target-only descriptive sensitivity, not neighbor adjustment")
ap.add_argument("--approval", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                                   "PROTOCOL_APPROVAL.md"))
a = ap.parse_args()
# Test-only acceleration. Production uses 2,000 score-view draws and 4,999 Q2 bootstrap-t draws.
B, Q2_DRAWS = 2000, 4999
_TEST_DRAWS = os.environ.get("HTE_TEST_BOOTSTRAP_DRAWS")
if _TEST_DRAWS is not None:
    B = Q2_DRAWS = int(_TEST_DRAWS)
    if B < 100 or B > 2000:
        sys.exit("REFUSED: HTE_TEST_BOOTSTRAP_DRAWS must be between 100 and 2000")
    if not a.allow_mock:
        sys.exit("REFUSED: reduced bootstrap draws are test-only and require --allow-mock")
    print(f"TEST ONLY: using {B} draws; this run is not confirmatory evidence")
TC = None
if a.truth_classes:  # v15: checked before any work, so a bad file fails fast
    TC = pd.read_csv(a.truth_classes, dtype=str)
    if not {"site", "date", "classes"} <= set(TC.columns):
        sys.exit("REFUSED: --truth-classes needs the columns site, date and classes")
    if set(TC.columns) - {"site", "date", "classes", "n_poc"}:
        sys.exit("REFUSED: --truth-classes must carry instrument classes only, never values")
USG, UNH = 35.5, 55.5


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def reparse(text):
    """v18: the shared parser in aggregate_lib (identical rule; one copy for scorer and exporter)."""
    return _shared_reparse(text)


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
if a.detector and em.get("detector_predictions_sha256") != sha(a.detector):
    problems.append("detector predictions missing from the manifest or changed since they were frozen (v12)")
if em.get("detector_predictions_sha256") and not a.detector:
    problems.append("the plan froze detector predictions; pass --detector (v12)")
if em.get("inputs_sha256") != sha(a.inputs):
    problems.append("model inputs changed since the evaluation manifest froze them")
if "prompts_sha256" not in em or em["prompts_sha256"] != sha(a.prompts):
    problems.append("prompts missing from the evaluation manifest or changed since freeze (rerun 13 after 08)")
_here = os.path.dirname(os.path.abspath(__file__))
for f, k in ((os.path.abspath(__file__), "scorer_sha256"), (os.path.join(_here, "bootstrap_lib.py"), "bootstrap_lib_sha256"),
             (os.path.join(_here, "protocol_lib.py"), "protocol_lib_sha256"),
             (os.path.join(_here, "aggregate_lib.py"), "aggregate_lib_sha256"),  # v18: shared repeat rule
             (os.path.join(_here, "validate_v5.py"), "validator_sha256")):
    if k in em and (not os.path.exists(f) or em[k] != sha(f)):
        problems.append(f"{os.path.basename(f)} missing or changed since the plan was frozen (the frozen code must score)")
plan = json.load(open(a.plan)) if os.path.exists(a.plan) else {}
CONFIRM = plan.get("mode") == "confirmatory"
if CONFIRM and plan.get("approval", {}).get("status") != "approved":
    problems.append("confirmatory plan lacks a dated approval by both partners (PROTOCOL_APPROVAL.md)")
if CONFIRM and (not os.path.exists(a.approval)
                or plan.get("approval", {}).get("record_sha256") != sha(a.approval)):
    problems.append("PROTOCOL_APPROVAL.md missing or changed since the plan froze its hash (v11)")
if CONFIRM and not a.comparator:
    problems.append("confirmatory scoring requires --comparator (the frozen contextual regression) (v11)")
if a.comparator and plan.get("comparator"):
    _cmp = plan["comparator"]
    if str(_cmp.get("status", "")).startswith("STALE"):
        problems.append("comparator artifacts are marked stale in the analysis plan; rebuild and refreeze before scoring")
    _cmp_dir = os.path.dirname(os.path.abspath(a.comparator))
    _cmp_hashes = [
        ("model_sha256", os.path.join(_cmp_dir, "comparator_model.json")),
        ("training_sha256", os.path.join(_cmp_dir, "comparator_training.csv")),
        ("predictions_sha256", a.comparator),
        ("all_variant_predictions_sha256", os.path.join(_cmp_dir, "comparator_predictions_all_variants.csv")),
        ("comparator_lib_sha256", os.path.join(_cmp_dir, "comparator_lib.py")),
        ("comparator_builder_sha256", os.path.join(_cmp_dir, "12_contextual_comparator.py")),
        ("context_builder_sha256", os.path.join(_cmp_dir, "context_lib.py")),
    ]
    for _key, _path in _cmp_hashes:
        if _cmp.get(_key) and (not os.path.exists(_path) or _cmp[_key] != sha(_path)):
            problems.append(f"comparator {_key} missing or changed since the plan was frozen")
_cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "design_config.json")
for _k in ("design_config_sha256", "design_config_frozen_sha256"):
    if em.get(_k) and (not os.path.exists(_cfg_path) or em[_k] != sha(_cfg_path)):
        problems.append(f"design_config.json changed since {_k} was recorded (radius, footprint or neighbor rule) (v12)")
if CONFIRM and not em.get("design_config_sha256"):
    problems.append("confirmatory inputs carry no design_config_sha256 (rebuild with 07_context.py)")
if em.get("population", "primary") != plan.get("population", "primary"):
    problems.append("the plan and the inputs describe different populations (v12)")
if CONFIRM:  # v12: fail closed when a hash the confirmatory chain depends on is absent
    need_h = ["scoring_key_sha256", "inputs_sha256", "prompts_sha256", "analysis_plan_sha256",
              "comparator_predictions_sha256", "scorer_sha256", "bootstrap_lib_sha256", "generator_sha256",
              "protocol_lib_sha256", "validator_sha256", "design_config_sha256", "design_config_frozen_sha256",
              "approval_sha256", "sample_manifest_sha256", "targets_sha256"]
    absent = [k for k in need_h if not em.get(k)]
    if absent:
        problems.append(f"the evaluation manifest lacks {absent} (v12: confirmatory scoring fails closed)")
if CONFIRM:  # v12 contract (ChatGPT v11 audit): the ACTIVE unit and filter must be the confirmatory ones
    if plan.get("inference", {}).get("analysis_unit") != "family_id":
        problems.append("confirmatory plan's active analysis unit is not family_id")
    if plan.get("primary_population", {}).get("eligibility_column") != "adjudicated_wildfire":
        problems.append("confirmatory plan's active eligibility column is not adjudicated_wildfire")
    if em.get("kind") != "confirmatory":
        problems.append("the evaluation manifest was not written from a confirmatory sample (07_context.py)")
    if a.allow_mock:
        problems.append("--allow-mock is refused in confirmatory mode")
MARGINS = plan.get("equivalence_margins", [])
POP = plan.get("primary_population", {"regions": [], "months": []})
INF = plan.get("inference", {})
UNIT = INF.get("analysis_unit", "cluster")
METHOD = INF.get("primary_method", "percentile_bootstrap")
Q2L = float(INF.get("q2_interval_level", 0.90))  # two-sided level of the Q2 equivalence interval
Q2M = INF.get("q2_method", "unit_t")  # v10 plan: bootstrap_t at 0.98 (simulation-calibrated)


def q2_interval(x):
    return bootstrap_t_interval(x, Q2L, draws=Q2_DRAWS) if Q2M == "bootstrap_t" else t_interval(x, Q2L)
GUARD = INF.get("guard", {"min_units": 20, "min_discordant_units": 5, "max_share_empty_bootstrap_draws": 0.05})
ELIG = POP.get("eligibility_column")
key = pd.read_csv(a.key)
if UNIT not in key or key[UNIT].isna().any() or (key[UNIT].astype(str).str.strip() == "").any():
    problems.append(f"analysis unit '{UNIT}' missing or blank for some targets in the scoring key")
if ELIG and (ELIG not in key or not key[ELIG].isin([True, False]).all()):
    problems.append(f"eligibility column '{ELIG}' missing or not boolean in the scoring key")
if CONFIRM:
    need_cols = ["family_id", "episode_id", "adjudicated_wildfire", "design_weight", "truth_pm25", "baseline_idw"]
    miss_k = [c for c in need_cols if c not in key]
    if miss_k:
        problems.append(f"confirmatory scoring key lacks {miss_k}")
    else:
        if not key.target_id.is_unique:
            problems.append("duplicate target IDs in the scoring key")
        wts = pd.to_numeric(key.design_weight, errors="coerce")
        if not (np.isfinite(wts).all() and (wts >= 1).all()):
            problems.append("design weights must be finite and at least 1")
        if not (np.isfinite(key.truth_pm25).all() and np.isfinite(key.baseline_idw).all()):
            problems.append("non-finite truth or IDW in the scoring key")
        if (key.groupby("episode_id").family_id.nunique() > 1).any():
            problems.append("an episode belongs to more than one family in the scoring key")
    if a.comparator:
        cp_ = pd.read_csv(a.comparator)
        if (set(cp_.target_id) != set(key.target_id) or cp_.target_id.duplicated().any()
                or not np.isfinite(pd.to_numeric(cp_.ctx_reg, errors="coerce")).all()):
            problems.append("comparator predictions must give exactly one finite value per target")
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
problems += frozen_run_problems(plan, man)  # v18.1: the same frozen-plan check the exporter uses
for mk, frozen in [("prompts_sha256", em.get("prompts_sha256")), ("inputs_sha256", em.get("inputs_sha256"))]:
    if man.get(mk) != frozen:
        problems.append(f"run manifest {mk} does not match the frozen evaluation manifest")
for col, mk in [("provider", "provider"), ("requested_model", "model"), ("temperature", "temperature"),
              ("api_version", "api_version"), ("max_attempts", "max_attempts"),
              ("retry_policy_version", "retry_policy_version"), ("retry_policy_sha256", "retry_policy_sha256")]:
    if col not in gen or gen[col].nunique() != 1 or gen[col].iloc[0] != man.get(mk):
        problems.append(f"{col} differs from the manifest, is missing, or varies across rows")
if "attempts" not in gen:
    problems.append("generation rows do not record actual HTTP attempts")
else:
    _attempts = pd.to_numeric(gen.attempts, errors="coerce")
    if _attempts.isna().any() or (_attempts < 1).any() or (_attempts > int(man.get("max_attempts", 0))).any():
        problems.append("actual HTTP attempts fall outside the frozen max_attempts bound")
GEN = plan.get("generation", {})
for gk, mk in [("provider", "provider"), ("model", "model"), ("temperature", "temperature"),
               ("max_tokens", "max_tokens"), ("order_seed", "order_seed"), ("effort", "effort"), ("thinking", "thinking"),
               ("api_version", "api_version"), ("max_attempts", "max_attempts"),
               ("retry_policy_version", "retry_policy_version"), ("retry_policy_sha256", "retry_policy_sha256")]:
    if GEN.get(gk) is not None and man.get(mk, "default" if mk in ("effort", "thinking") else None) != GEN[gk]:
        problems.append(f"run {mk} = {man.get(mk)!r}; the frozen plan requires {GEN[gk]!r} (v11)")
    if CONFIRM and GEN.get(gk) is None:
        problems.append(f"confirmatory plan does not fix generation.{gk} (v11)")
if CONFIRM and (gen.returned_model.astype(str) != gen.requested_model.astype(str)).any():
    problems.append("returned model differs from the requested snapshot on some rows (v11)")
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
if gen.is_mock.any() and (CONFIRM or not a.allow_mock):
    problems.append("mock rows present (use --allow-mock only to test code)")
if problems:
    sys.exit("REFUSED:\n  " + "\n  ".join(problems))
if gen.is_mock.any():
    print("WARNING: MOCK RUN. These numbers test the code, not any AI model.\n")
gen["ai_pm25_ug_m3"] = rp
# v12 out-of-range policy: every finite value >= 0 is kept as the model's answer; values above 1,000
# ug/m3 (beyond any daily EPA reading in the study frame) are counted and listed, never edited
OOR = gen[gen.ai_pm25_ug_m3 > 1000]


# ---------- assemble one value per target x method ----------
def collapse(g):
    """v18: the shared repeat rule (>= MIN_VALID_REPEATS valid repeats, median) from aggregate_lib."""
    return repeat_estimate(g.ai_pm25_ug_m3.tolist())


est = gen.groupby(["target_id", "generation_condition"]).apply(collapse, include_groups=False).unstack()
# v18: the per-target estimates the analysis uses (AI answers only, no truth), so the exported theme
# dataset can be checked against them row for row
est.rename_axis(None, axis=1).reset_index().to_csv(a.out.replace(".csv", "_estimates.csv"), index=False)
spread = gen.dropna(subset=["ai_pm25_ug_m3"]).groupby(["generation_condition", "target_id"]).ai_pm25_ug_m3.std()
df = key.set_index("target_id").join(est).rename(columns={"baseline_idw": "idw"})
if a.comparator:
    df = df.join(pd.read_csv(a.comparator).set_index("target_id")[["ctx_reg"]])
if a.detector:
    dp_ = pd.read_csv(a.detector)
    if set(dp_.target_id) != set(df.index) or dp_.target_id.duplicated().any():
        sys.exit("REFUSED: detector predictions must give exactly one flag per target")
    df = df.join(dp_.set_index("target_id")[["det_flag"]])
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
    """Rate of x among rows in mask; unit weighting averages per-unit rates.
    v11: rows carry design weights (N/n) when the sampler oversampled a stratum."""
    if not mask.any():
        return np.nan
    wt = d["design_weight"] if "design_weight" in d else None
    if w == "pooled":
        return float(x[mask].mean()) if wt is None else float((x[mask] * wt[mask]).sum() / wt[mask].sum())
    return cluster_rate(d, mask, x, wt)


def metrics(d, c, w="unit"):
    v, t = d[c], d.truth_pm25
    usg, low, unh = t >= USG, t < USG, t >= UNH
    flag, avail = (v >= USG).astype(float), v.notna()
    ok = avail & (t > 0)
    lv, lt = np.log1p(v[ok]), np.log1p(t[ok])
    # v12 (ChatGPT v11 audit): coverage uses the same unit and design weighting as every rate; the
    # compression slope is a design-weighted least-squares fit (row weights, not unit-equalized)
    dw = d["design_weight"][ok] if "design_weight" in d else None
    slope = (float(np.polyfit(lt, lv, 1, w=None if dw is None else np.sqrt(dw))[0])
             if ok.sum() >= 5 and lt.std() > 0 else np.nan)
    return {"coverage": wrate(d, pd.Series(True, index=d.index), avail.astype(float), w),
            "miss_usg": 1 - wrate(d, usg, flag, w),
            "miss_usg_smoke": 1 - wrate(d, usg & d.smoke, flag, w),
            "miss_usg_available": 1 - wrate(d, usg & avail, flag, w),
            "false_alarm": wrate(d, low & avail, flag, w),
            "false_alarm_all_targets": wrate(d, low, flag, w),
            "false_alarm_smoke": wrate(d, low & d.smoke & avail, flag, w),
            # Missing low-day answers are shown as a sensitivity interval: all quiet vs all alarms.
            "false_alarm_smoke_missing_quiet": wrate(d, low & d.smoke, flag, w),
            "false_alarm_smoke_missing_alarm": wrate(d, low & d.smoke,
                                                       flag.where(avail, 1.0), w),
            "unavailable_on_low_days": int((low & ~avail).sum()),
            "unavailable_on_smoke_low_days": int((low & d.smoke & ~avail).sum()),
            "miss_unhealthy": 1 - wrate(d, unh, (v >= UNH).astype(float), w),
            "median_ratio_usg": float((v / t)[usg & avail].median()) if (usg & avail).any() else np.nan,
            "compression_slope": slope,
            "mae": wrate(d, avail, (v - t).abs(), w),
            # v17 (ChatGPT Dec 5 audit): error summaries beside the event metrics; none is a primary endpoint
            "rmse": float(np.sqrt(wrate(d, avail, (v - t) ** 2, w))) if avail.any() else np.nan,
            "median_abs_error": float((v - t).abs()[avail].median()) if avail.any() else np.nan,
            "mean_bias": wrate(d, avail, (v - t), w)}


CONTRASTS = {
    "PRIMARY arm_b - idw": [(1, "arm_b"), (-1, "idw")],
    "KEY FAIR arm_n_masked - idw": [(1, "arm_n_masked"), (-1, "idw")],
    "exploratory (unequal information): arm_b - ctx_reg": [(1, "arm_b"), (-1, "ctx_reg")],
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
          " (pass --comparator for exploratory, unequal-information arm_b - ctx_reg)\n")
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
            lo, hi = (np.nan, np.nan) if k in {"unavailable_on_low_days", "unavailable_on_smoke_low_days"} else np.nanpercentile(boot[(c, k)], [2.5, 97.5])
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
if dprim.empty:
    sys.exit("STOP: the primary population is empty (check regions, months and the eligibility column)")
rows_p, boot_p, n_cl_p = score_view(dprim, "primary")
rows_s, _, _ = score_view(dprim, "primary, site-day weighted (sensitivity)", "pooled")
rows_a, _, n_cl_a = score_view(df, "all regions and months (exploratory)")
full = pd.DataFrame(rows_p + rows_s + rows_a)  # full precision: every verdict below reads this
full["interval_method"] = "percentile_bootstrap"

# ---------- verdict (primary population, full precision) ----------
pm = (dprim.truth_pm25 >= USG) & dprim.smoke
det_b = (dprim.arm_b >= USG).astype(float) if "arm_b" in dprim else None
det_i = (dprim.idw >= USG).astype(float)
WT = dprim["design_weight"] if "design_weight" in dprim else None
d_u = unit_differences(dprim, pm, 1 - det_b, 1 - det_i, weight=WT) if det_b is not None else pd.Series(dtype=float)
boot_prim = boot_p[(PRIM, "miss_usg_smoke")].values
sel = (full.population == "primary") & (full.comparison == PRIM) & (full.metric == "miss_usg_smoke")
pr = full[sel].iloc[0]
t95, t90, tq2 = t_interval(d_u.values, 0.95), t_interval(d_u.values, 0.90), q2_interval(d_u.values)
ints = {"unit_t": (t95, t90, tq2),
        "percentile_bootstrap": ((pr.ci95_low, pr.ci95_high), (pr.ci90_low, pr.ci90_high), (pr.ci90_low, pr.ci90_high))}
(lo, hi), (lo90, hi90), (lo_q2, hi_q2) = ints[METHOD]
p_flip = sign_flip_p(d_u.values)
recov = int(((det_b == 1) & (det_i == 0) & pm).sum()) if det_b is not None else 0
loss = int(((det_b == 0) & (det_i == 1) & pm).sum()) if det_b is not None else 0
any_dis = int(((det_b != det_i) & pm).groupby(dprim.cluster).any().sum()) if det_b is not None else 0
ok, why = inference_guard(d_u.values, boot_prim, GUARD["min_units"], GUARD["min_discordant_units"],
                          GUARD["max_share_empty_bootstrap_draws"])
SUPPLEMENT = plan.get("population") == "supplement" or em.get("population") == "supplement"
if SUPPLEMENT:  # v12: the localized-extremes supplement is descriptive by design
    ok, why = False, list(why) + ["SUPPLEMENT population: descriptive by design, no Q1 or Q2 verdict"]
# the published primary interval is the plan's method (v10: scores.csv used to show the bootstrap)
full.loc[sel, ["boot_ci95_low", "boot_ci95_high", "boot_ci90_low", "boot_ci90_high"]] = \
    [pr.ci95_low, pr.ci95_high, pr.ci90_low, pr.ci90_high]
full.loc[sel, ["ci95_low", "ci95_high", "ci90_low", "ci90_high", "interval_method"]] = [lo, hi, lo90, hi90, METHOD]
full.loc[sel, ["q2_ci_low", "q2_ci_high", "q2_level", "q2_method"]] = \
    [lo_q2, hi_q2, Q2L if METHOD == "unit_t" else 0.90, Q2M if METHOD == "unit_t" else "percentile_bootstrap"]
full.loc[sel, "sign_flip_p"] = p_flip
full.round(4).to_csv(a.out, index=False)
out = full.round(3)


def q1_of(l, h, p):
    if l > 0 and p < 0.05:
        return "detectably MORE misses than IDW"
    if h < 0 and p < 0.05:
        return "detectably FEWER misses than IDW"
    if (l > 0 or h < 0) and p >= 0.05:
        return f"not established (interval excludes 0 but sign-flip p = {p:.3f})"
    return "no difference detected (not proof of equality)"


def q2_of(l90, h90):
    return {m: (-m < l90 and h90 < m) for m in MARGINS}


# ---------- v13: the finite frame (ChatGPT v12 audit; PROPOSED as the primary interpretation) ----------
HAS_CELLS = {"N_cell", "n_cell", "design_weight", "stratum"} <= set(dprim.columns) and det_b is not None
FF = (finite_frame_interval(dprim, pm, ((1 - det_b) - (1 - det_i)).values, "cluster", "stratum") if HAS_CELLS
      else (np.nan, np.nan, 0, 0))
FHW = frame_hoeffding_halfwidth(dprim, pm, "cluster", "stratum") if HAS_CELLS else (np.nan, False)
PRIMARY_FRAME = INF.get("primary_interpretation", "family_generalization") == "finite_frame"
est_ = float(d_u.mean()) if len(d_u) else np.nan
# v14 (ChatGPT v13 audit, PROPOSED): the known-frame estimator. The registry knows IDW for every frame
# site-day, so the frame IDW miss rate is exact and only the AI miss rate is sampled. The sampled outcome
# then ranges over [0, 1] instead of [-1, 1], which halves the conservative bound.
FRAME_EST = INF.get("frame_estimator", "paired")
KF_PROBS = (known_frame_problems(dprim, pm, (1 - det_i).values, "cluster", "stratum")
            if HAS_CELLS and "cell_idw_miss_rate" in dprim else ["no cell_idw_miss_rate column (sample predates v14)"])
KF_OK = HAS_CELLS and not KF_PROBS
if KF_OK:
    kf_est, kf_tab = known_frame_estimate(dprim, pm, (1 - det_b).values, "cluster", "stratum")
    KHW = frame_hoeffding_halfwidth(dprim, pm, "cluster", "stratum", lower=0.0, upper=1.0)
else:
    kf_est, kf_tab, KHW = np.nan, None, (np.nan, False)
# v15 (ChatGPT v14 audit, P0): no silent substitution. A plan that approves known_frame_idw either gets it,
# or the run stops, or the team accepts a labeled PROTOCOL DEVIATION (--accept-estimator-deviation).
if HAS_CELLS:
    FRAME_USED, DEVIATION = choose_frame_estimator(FRAME_EST, KF_OK, KF_PROBS, a.accept_estimator_deviation)
else:  # no sampling cells (engineering pilot): no frame result at all, so nothing is substituted
    FRAME_USED, DEVIATION = "none (no sampling cells)", ""
USE_KF = FRAME_USED == "known_frame_idw"
f_est, f_hw, f_exact = (kf_est, KHW[0], KHW[1]) if USE_KF else (est_, FHW[0], FHW[1])
f_name = ("known-frame estimator: design-weighted arm_b miss rate minus the EXACT frame IDW miss rate"
          if USE_KF else "paired estimator: arm_b minus IDW on the same sampled site-days")
f_note = f" [{DEVIATION}]" if DEVIATION else ""
# v14: generation variability, reported apart from sampling: the frame estimate from each single arm_b
# repeat instead of the median of three (an unparsed repeat counts as a miss, as everywhere)
REP_EST = {}
if det_b is not None and "repeat" in gen:
    _gb = gen[gen.generation_condition == "arm_b"]
    for k_ in sorted(_gb["repeat"].unique()):
        vk = _gb[_gb["repeat"] == k_].set_index("target_id").ai_pm25_ug_m3.reindex(dprim.target_id).values
        miss_k = 1 - (pd.Series(vk, index=dprim.index) >= USG).astype(float)
        if USE_KF:
            REP_EST[int(k_)] = known_frame_estimate(dprim, pm, miss_k.values, "cluster", "stratum")[0]
        else:
            REP_EST[int(k_)] = float(unit_differences(dprim, pm, miss_k, 1 - det_i, weight=WT).mean())
REP_RANGE = (min(REP_EST.values()), max(REP_EST.values())) if REP_EST else (np.nan, np.nan)
if np.isfinite(f_hw) and f_exact:
    flo, fhi = max(-1.0, f_est - f_hw), min(1.0, f_est + f_hw)
    fdir = "FEWER" if fhi < 0 else ("MORE" if flo > 0 else None)
    # v16.1: require all three single-repeat estimates to share the frame-bound direction.
    # This is a descriptive stability screen, not a significance test or winner declaration.
    rep_vals = list(REP_EST.values())
    REP_AGREE = (not rep_vals or (fdir == "FEWER" and all(v_ < 0 for v_ in rep_vals))
                 or (fdir == "MORE" and all(v_ > 0 for v_ in rep_vals)))
    if fdir and not REP_AGREE:
        fdir_note = (f" (direction NOT stated: single-repeat estimates {', '.join(f'{v_:+.3f}' for v_ in rep_vals)} "
                     f"do not all agree, so generation variability could reverse it)")
        fdir = None
    else:
        fdir_note = ""
    frame_txt = (f"FRAME RESULT ({'primary' if PRIMARY_FRAME else 'secondary'}{', SUPPLEMENT' if SUPPLEMENT else ''}; "
                 f"{f_name}): across these {len(d_u)} families, {f_est:+.3f} in the smoke-supported 35.5-threshold-high site-day miss rate; "
                 f"conservative frame bound [{flo:+.3f}, {fhi:+.3f}] "
                 + ("(zero width: the design-based high-day sampling component is zero for this finite frame; "
                    f"single-repeat estimate range [{REP_RANGE[0]:+.3f}, {REP_RANGE[1]:+.3f}]) "
                    if f_hw == 0 and np.isfinite(REP_RANGE[0]) else "")
                 + f"(design-based sampling component only; conditional on the selected reference values and "
                 f"realized outputs under the frozen generation settings. Measurement, episode-adjudication, "
                 f"generation, selection and external-generalization uncertainties remain) -> "
                 + (f"repeat-consistent descriptive direction: all three single-repeat estimates indicate "
                    f"{fdir.lower()} misses for arm_b than IDW; not a significance test or proof of practical "
                    f"superiority" if fdir else "no repeat-consistent direction shown (not proof of equality)")
                 + fdir_note + f_note)
elif np.isfinite(f_hw):  # v14 (ChatGPT v13 audit): no formal bound claim when the domain cuts through cells
    flo = fhi = np.nan
    frame_txt = (f"FRAME RESULT: {f_est:+.3f} ({f_name}); bound NOT stated because the domain cuts through "
                 f"sampling cells, so the cell sizes do not describe it" + f_note)
else:
    flo = fhi = np.nan
    frame_txt = "FRAME RESULT: n/a (this scoring key has no sampling cells, as in the engineering pilot)"
# repeat-to-repeat variation the frame bound leaves out: arm_b repeats on both sides of 35.5
_rep = gen[gen.generation_condition == "arm_b"].dropna(subset=["ai_pm25_ug_m3"])
_unstable = (_rep.assign(f=_rep.ai_pm25_ug_m3 >= USG).groupby("target_id").f.nunique() > 1)
_pm_ids = set(dprim.loc[pm, "target_id"])
UNSTABLE = float(_unstable[_unstable.index.isin(_pm_ids)].mean()) if _unstable.index.isin(_pm_ids).any() else np.nan

if not ok:
    verdict = "DESCRIPTIVE ONLY: " + "; ".join(why) + ". Q1/Q2 not stated."
    if recov == 0 and loss == 0:
        verdict += (f" Observation: AI and IDW made the same call on every one of the {int(pm.sum())} "
                    f"smoke-supported 35.5-threshold-high days ({len(d_u)} units).")
    elif len(d_u) and (np.abs(d_u.values) < 1e-12).all():
        verdict += (f" Observation: net differences are zero, but AI recovered {recov} days IDW missed and "
                    f"lost {loss} days IDW caught; they cancel within units.")
else:
    q2 = q2_of(lo_q2, hi_q2)
    verdict = (f"Q1 difference: {q1_of(lo, hi, p_flip)} (assumes no rare, extreme units missing from the sample; "
               f"see plan inference.q1_assumption) | Q2 equivalence, DESCRIPTIVE SENSITIVITY ONLY "
               f"({Q2L:.0%} {Q2M} interval) "
               + "; ".join(f"within +/-{m * 100:.0f} points: {'yes' if v else 'not shown'}" for m, v in q2.items())
               + f" | method: {METHOD}, sign-flip p = {p_flip:.3f}")
    vals = d_u.values
    f1 = f2 = 0
    for i in range(len(vals)):
        rest = np.delete(vals, i)
        # v12: the guard is re-run too; losing a verdict is a change (ChatGPT v11 audit)
        g_ok = (len(rest) >= GUARD["min_units"] and int((np.abs(rest) > 1e-12).sum()) >= GUARD["min_discordant_units"]
                and np.std(rest, ddof=1) > 1e-12)
        l_, h_ = t_interval(rest, 0.95)
        f1 += (not g_ok) or q1_of(l_, h_, sign_flip_p(rest)) != q1_of(*t95, p_flip)
        f2 += (not g_ok) or q2_of(*q2_interval(rest)) != q2_of(*tq2)
    if f1 or f2:
        verdict += f" | FRAGILE: dropping one unit changes Q1 ({f1} units) or Q2 ({f2} units)"
    if lo > 0 or hi < 0:  # v11: how many unseen opposite-sign units would erase the Q1 interval?
        k_worst = tipping_point(vals, 0.95)
        opp = vals[vals < 0] if lo > 0 else vals[vals > 0]
        k_obs = tipping_point(vals, 0.95, worst=float(opp.min() if lo > 0 else opp.max())) if len(opp) else None
        verdict += (f" | TIPPING POINT (illustration, t interval only): {k_worst} unseen unit(s) at the most "
                    f"extreme possible difference, or "
                    f"{k_obs if k_obs is not None else 'n/a (no opposite-sign unit observed)'} at the most extreme "
                    f"observed opposite difference, would put 0 back in the 95% interval")
verdict = (frame_txt + " | GENERALIZATION DIAGNOSTIC (Q1, assumption-dependent): " + verdict if PRIMARY_FRAME
           else verdict + " | " + frame_txt)
# v16.1: pair the family-weighted primary miss estimand with family-weighted
# answered-case false alarms and show design-weighted scorecard rates separately.
# Missing low-day outputs are bounded by treating them all as quiet vs all as alarms.
if {"arm_b", "idw"} <= set(dprim.columns):
    mb_u, mi_u = metrics(dprim, "arm_b", "unit"), metrics(dprim, "idw", "unit")
    mb_w, mi_w = metrics(dprim, "arm_b", "pooled"), metrics(dprim, "idw", "pooled")
    FA_B, FA_I = mb_u["false_alarm_smoke"], mi_u["false_alarm_smoke"]
    verdict += (f" | FALSE-ALARM PRICE (family-weighted; answered smoke-supported lows): "
                f"arm_b {FA_B:.1%}, IDW {FA_I:.1%}; "
                f"family-weighted missing-answer ranges arm_b [{mb_u['false_alarm_smoke_missing_quiet']:.1%}, "
                f"{mb_u['false_alarm_smoke_missing_alarm']:.1%}], IDW "
                f"[{mi_u['false_alarm_smoke_missing_quiet']:.1%}, {mi_u['false_alarm_smoke_missing_alarm']:.1%}]; "
                f"design-weighted answered-case scorecard rates arm_b {mb_w['false_alarm_smoke']:.1%}, "
                f"IDW {mi_w['false_alarm_smoke']:.1%}")
else:
    FA_B = FA_I = np.nan
infl = leave_one_out(d_u.values)
tp_worst = tipping_point(d_u.values, 0.95) if len(d_u) >= 2 else None
inference_rows = [{"population": "primary", "comparison": PRIM, "metric": "miss_usg_smoke",
                   "estimate": float(d_u.mean()) if len(d_u) else np.nan, "units": len(d_u),
                   "units_nonzero_net": int((np.abs(d_u) > 1e-12).sum()), "units_any_disagreement": any_dis,
                   "ai_recovers_days": recov, "ai_loses_days": loss, "sign_flip_p": p_flip,
                   "t_ci95": t95, "t_ci90": t90, "q2_ci": tq2, "q2_level": Q2L, "q2_method": Q2M,
                   "bootstrap_ci95": (pr.ci95_low, pr.ci95_high), "bootstrap_ci90": (pr.ci90_low, pr.ci90_high),
                   "loo_min": float(infl.min()) if len(infl) else np.nan,
                   "loo_max": float(infl.max()) if len(infl) else np.nan, "primary_method": METHOD,
                   "tipping_point_units_at_worst": tp_worst,
                   # v12-v13: distribution-free (any bounded distribution) but assumes independent units; conservative
                   "hoeffding_ci95": hoeffding_interval(d_u.values, 0.95) if len(d_u) else (np.nan, np.nan),
                   # v12: describes THIS frame of families (day sampling only, with FPC); confirmatory keys only
                   "finite_frame_ci95": FF[:2], "finite_frame_single_row_cells": FF[2],
                   # v13: zero sample spread in a sampled cell is not zero uncertainty; the bound below is
                   "finite_frame_degenerate_cells": FF[3],
                   # v15 (ChatGPT v14 audit): frame_* fields describe the estimator USED (v14 exported the
                   # used bound beside the PAIRED half-width); paired_* and known_frame_* name their estimator
                   "frame_estimate": f_est, "frame_bound": (flo, fhi), "frame_bound_half_width": f_hw,
                   "frame_bound_exact_cells": f_exact,
                   "paired_frame_estimate": est_, "paired_frame_half_width": FHW[0],
                   "paired_frame_exact_cells": FHW[1],
                   "frame_estimator_requested": FRAME_EST, "frame_estimator_used": FRAME_USED,
                   "protocol_deviation": DEVIATION,
                   "known_frame_estimate": kf_est, "known_frame_half_width": KHW[0],
                   "known_frame_ai_rate": float(kf_tab.ai_rate.mean()) if kf_tab is not None else np.nan,
                   "known_frame_idw_rate": float(kf_tab.idw_frame_rate.mean()) if kf_tab is not None else np.nan,
                   "known_frame_problems": " | ".join(KF_PROBS) if not KF_OK else "",
                   "false_alarm_smoke_arm_b": FA_B, "false_alarm_smoke_idw": FA_I,
                   "single_repeat_estimates": json.dumps({str(k): v for k, v in REP_EST.items()}),
                   "single_repeat_range": REP_RANGE,
                   "arm_b_repeat_flag_unstable_share": UNSTABLE,
                   "primary_interpretation": "finite_frame" if PRIMARY_FRAME else "family_generalization",
                   "guard_ok": ok, "guard_reasons": " | ".join(why)}]
for wname, months in POP.get("season_sensitivities", {}).items():  # point estimate + unit t interval
    sub = dprim[dprim.month.isin(months)]
    psub = (sub.truth_pm25 >= USG) & sub.smoke
    du = unit_differences(sub, psub, 1 - (sub.arm_b >= USG).astype(float), 1 - (sub.idw >= USG).astype(float),
                          weight=sub["design_weight"] if "design_weight" in sub else None)
    inference_rows.append({"population": f"primary, {wname} only (season sensitivity)", "comparison": PRIM,
                           "metric": "miss_usg_smoke", "estimate": float(du.mean()) if len(du) else np.nan,
                           "units": len(du), "units_nonzero_net": int((du != 0).sum()),
                           "sign_flip_p": sign_flip_p(du.values),
                           "t_ci95": t_interval(du.values, 0.95), "t_ci90": t_interval(du.values, 0.90),
                           "primary_method": "unit_t (sensitivity)"})
RS = INF.get("radius_sensitivity_km")  # v12: common-target sensitivity when the frozen radius is wider
if RS:
    n_in = inp.context_json.map(lambda s: sum(n["km"] <= RS for n in json.loads(s)["neighbors"]))
    sub = dprim[dprim.target_id.map(n_in).values >= 3]
    psub = (sub.truth_pm25 >= USG) & sub.smoke
    du = unit_differences(sub, psub, 1 - (sub.arm_b >= USG).astype(float), 1 - (sub.idw >= USG).astype(float),
                          weight=sub["design_weight"] if "design_weight" in sub else None)
    inference_rows.append({"population": (f"primary, common-support subset: targets with >= 3 neighbors within "
                                          f"{RS:g} km (both methods used the frozen-radius inputs; not a {RS:g} km "
                                          f"re-estimation)"),
                           "comparison": PRIM, "metric": "miss_usg_smoke",
                           "estimate": float(du.mean()) if len(du) else np.nan, "units": len(du),
                           "units_nonzero_net": int((du != 0).sum()), "sign_flip_p": sign_flip_p(du.values),
                           "t_ci95": t_interval(du.values, 0.95), "t_ci90": t_interval(du.values, 0.90),
                           "primary_method": "unit_t (sensitivity; AI and IDW both saw the frozen-radius neighbors)"})
if TC is not None:  # v15: truth-instrument sensitivity (descriptive; 21_truth_instrument_audit.py)
    cls_of = dict(zip(zip(TC.site, TC.date), TC.classes))
    sd_keys = list(zip(inp.loc[dprim.target_id, "site"].astype(str), inp.loc[dprim.target_id, "date"].astype(str)))
    t640_only = np.array([cls_of.get(k_) == "t640" for k_ in sd_keys])
    no_class = sum(k_ not in cls_of for k_ in sd_keys)
    sub = dprim[~t640_only]
    psub = (sub.truth_pm25 >= USG) & sub.smoke
    du = unit_differences(sub, psub, 1 - (sub.arm_b >= USG).astype(float), 1 - (sub.idw >= USG).astype(float),
                          weight=sub["design_weight"] if "design_weight" in sub else None)
    inference_rows.append({"population": ("primary, without site-days whose truth rests on a Teledyne T640 alone "
                                          "(truth-instrument sensitivity, descriptive)"),
                           "comparison": PRIM, "metric": "miss_usg_smoke",
                           "estimate": float(du.mean()) if len(du) else np.nan, "units": len(du),
                           "units_nonzero_net": int((du != 0).sum()),
                           "sign_flip_p": sign_flip_p(du.values) if len(du) else np.nan,
                           "t_ci95": t_interval(du.values, 0.95) if len(du) > 1 else (np.nan, np.nan),
                           "primary_method": "unit_t (sensitivity)",
                           "guard_reasons": (f"{int(t640_only.sum())} T640-only site-days dropped; {no_class} "
                                             f"site-day(s) had no instrument class")})
for ucol in INF.get("sensitivity_units", []):  # e.g. episode_id in the confirmatory key
    if ucol not in key:
        inference_rows.append({"population": f"primary, unit = {ucol} (sensitivity)", "comparison": PRIM,
                               "guard_reasons": f"column {ucol} not in this scoring key"})
        continue
    du = unit_differences(dprim.assign(cluster=dprim[ucol].astype(str)), pm, 1 - det_b, 1 - det_i, weight=WT)
    # v11: episodes nest in families; the interval clusters on the plan's unit (ChatGPT v10 audit)
    fam_of = dprim[pm].groupby(dprim.loc[pm, ucol].astype(str))[UNIT].agg(lambda s: s.astype(str).unique().tolist())
    multi = int((fam_of.map(len) > 1).sum())
    fam = fam_of.map(lambda v: v[0]).reindex(du.index)
    inference_rows.append({"population": f"primary, unit = {ucol} (sensitivity)", "comparison": PRIM,
                           "metric": "miss_usg_smoke", "estimate": float(du.mean()), "units": len(du),
                           "clusters": int(fam.nunique()),
                           "t_ci95": clustered_mean_interval(du.values, fam.values, 0.95),
                           "t_ci90": clustered_mean_interval(du.values, fam.values, 0.90),
                           "primary_method": f"mean over {ucol}, interval clustered on {UNIT} (sensitivity)",
                           "guard_reasons": (f"{multi} {ucol} values span more than one {UNIT}" if multi else "")})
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

# ---------- recovery matrix (v10): which days does each method catch that IDW does not? ----------
rec_rows = []
low_p = dprim.truth_pm25 < USG
# v12: the proposed secondary detection benchmark (17_detection_benchmark.py) gives flags, not
# concentrations, so it enters this matrix and the ceiling table only (never a concentration metric)
DET = ([("logit_detector (secondary, flags only)", dprim.det_flag.astype(bool), pd.Series(True, index=dprim.index))]
       if "det_flag" in dprim else [])
for c, f_c, av in [(c, dprim[c] >= USG, dprim[c].notna()) for c in conds if c != "idw"] + DET:
    f_i = dprim.idw >= USG
    f_c_f, low_av = f_c.astype(float), low_p & av
    hi_u, lo_u = set(dprim.loc[pm, "cluster"]), set(dprim.loc[low_p, "cluster"])
    rec_rows.append({"method": c, "smoke_usg_days": int(pm.sum()),
                     # v12: an unavailable answer is its own category (it counts as a miss by policy on
                     # high days), never "both quiet" on low days (ChatGPT v11 audit)
                     "both_detect": int((f_c & f_i & pm).sum()), "method_recovers": int((f_c & ~f_i & pm).sum()),
                     "method_loses": int((~f_c & f_i & pm & av).sum()),
                     "both_miss": int((~f_c & ~f_i & pm & av).sum()),
                     "unavailable_on_smoke_usg": int((~av & pm).sum()),
                     "unavailable_on_smoke_usg_idw_flagged": int((~av & f_i & pm).sum()),
                     "below_line_days": int(low_p.sum()), "both_quiet": int((~f_c & ~f_i & low_av).sum()),
                     "method_only_false_alarm": int((f_c & ~f_i & low_p).sum()),
                     "idw_only_false_alarm": int((~f_c & f_i & low_av).sum()),
                     "both_false_alarm": int((f_c & f_i & low_p).sum()), "unavailable_on_low": int((~av & low_p).sum()),
                     # raw sample proportions (labeled), then unit- and design-weighted bounds that match
                     # the weighting of every miss rate (v12)
                     "false_alarm_raw_lower": float((f_c & low_p).sum() / low_p.sum()) if low_p.any() else np.nan,
                     "false_alarm_raw_upper": float(((f_c | ~av) & low_p).sum() / low_p.sum()) if low_p.any() else np.nan,
                     "false_alarm_rate_lower": wrate(dprim, low_p, f_c_f) if low_p.any() else np.nan,
                     "false_alarm_rate_upper": wrate(dprim, low_p, (f_c | ~av).astype(float)) if low_p.any() else np.nan,
                     "false_alarm_rate_complete_case": wrate(dprim, low_av, f_c_f) if low_av.any() else np.nan,
                     "units_with_high": len(hi_u), "units_with_low": len(lo_u), "units_with_both": len(hi_u & lo_u),
                     # v12 paired common-family view: detection and false alarms over the SAME families
                     "detect_rate_common_units": (wrate(dprim, pm & dprim.cluster.isin(hi_u & lo_u), f_c_f)
                                                  if hi_u & lo_u else np.nan),
                     "idw_detect_rate_common_units": (wrate(dprim, pm & dprim.cluster.isin(hi_u & lo_u),
                                                            f_i.astype(float)) if hi_u & lo_u else np.nan),
                     "false_alarm_rate_common_units_complete_case": (
                         wrate(dprim, low_av & dprim.cluster.isin(hi_u & lo_u), f_c_f)
                         if (low_av & dprim.cluster.isin(hi_u & lo_u)).any() else np.nan)})
rec = pd.DataFrame(rec_rows)
rec.to_csv(a.out.replace(".csv", "_recovery.csv"), index=False)

# ---------- ceiling diagnostic (exploratory, input-known strata) ----------
ceil_rows = []
dprim_low = dprim.truth_pm25 < USG
for stratum, smask in (("all neighbors below 35.5", dprim.max_neighbor < USG),
                       ("a neighbor at or above 35.5", dprim.max_neighbor >= USG)):
    for c, flag, av in [(c, dprim[c] >= USG, dprim[c].notna()) for c in conds] + DET:
        hi_m, lo_m = pm & smask, dprim_low & smask
        ls_m = lo_m & dprim.smoke
        n_ls = int(ls_m.sum())
        ceil_rows.append({"stratum": stratum, "method": c, "smoke_usg_days": int(hi_m.sum()),
                          "units_with_smoke_usg": int(dprim.loc[hi_m, "cluster"].nunique()),
                          "flagged_usg": int((flag & hi_m).sum()), "unavailable_on_usg": int((~av & hi_m).sum()),
                          # v11 key secondary (descriptive): unit-weighted recovery, missing answers count as misses
                          "recovery_rate_unit_weighted": wrate(dprim, hi_m, flag.astype(float)) if hi_m.any() else np.nan,
                          "below_line_days": int(lo_m.sum()), "false_alarms": int((flag & lo_m).sum()),
                          "smoke_below_line_days": n_ls, "smoke_false_alarms": int((flag & ls_m).sum()),
                          "units_with_smoke_below_line": int(dprim.loc[ls_m, "cluster"].nunique()),
                          "smoke_false_alarm_raw_lower": (flag & ls_m).sum() / n_ls if n_ls else np.nan,
                          "smoke_false_alarm_raw_upper": ((flag | ~av) & ls_m).sum() / n_ls if n_ls else np.nan,
                          # v12: weighted the same way as the recovery rate (units, then design weights)
                          "smoke_false_alarm_rate_lower": wrate(dprim, ls_m, flag.astype(float)) if n_ls else np.nan,
                          "smoke_false_alarm_rate_upper": wrate(dprim, ls_m, (flag | ~av).astype(float)) if n_ls else np.nan,
                          "units_with_both": len(set(dprim.loc[hi_m, "cluster"]) & set(dprim.loc[ls_m, "cluster"])),
                          "unavailable_on_low": int((~av & lo_m).sum())})
ceil = pd.DataFrame(ceil_rows)
ceil.to_csv(a.out.replace(".csv", "_ceiling.csv"), index=False)

# ---------- v14: forecast-verification view (descriptive) and the ceiling mechanism ----------
# Air-quality forecasters score threshold calls with a 2x2 table: probability of detection (POD), false
# alarm ratio (FAR), success ratio (1 - FAR), critical success index (CSI), frequency bias and the Peirce
# skill score (POD minus false alarm rate). NOAA draws PM2.5 forecast skill on Roebber's (2009) performance
# diagram. Here the table is pooled at site-day level and DESIGN-WEIGHTED, so it estimates frame totals
# (a raw table from an outcome-enriched sample would inflate precision). Highs: smoke-supported 35.5-threshold-high study-defined site-days,
# an unavailable answer counts as a miss. Lows: smoke-supported days below the line with an answer.
# exceeds_max_neighbor_*: share of answers above the highest neighbor reading, the only way any method
# can flag a hidden extreme (IDW never does, by construction; a check on the arithmetic).
def sedi(h, f):
    """Ferro and Stephenson (2011, Weather and Forecasting 26:699-713), eq. for SEDI; NaN when h or f is 0 or 1."""
    if not (np.isfinite(h) and np.isfinite(f)) or min(h, f) <= 0 or max(h, f) >= 1:
        return np.nan
    num = np.log(f) - np.log(h) - np.log(1 - f) + np.log(1 - h)
    den = np.log(f) + np.log(h) + np.log(1 - f) + np.log(1 - h)
    return float(num / den)


cont_rows = []
w_all = dprim["design_weight"].astype(float) if "design_weight" in dprim else pd.Series(1.0, index=dprim.index)
lo_s = dprim_low & dprim.smoke
# v17: an always-high reference row shows what a method that never misses costs in false alarms
_ALL = pd.Series(True, index=dprim.index)
REFERENCE = [("always_usg_reference", _ALL, _ALL)]
for c, flag, av in [(c, dprim[c] >= USG, dprim[c].notna()) for c in conds] + DET + REFERENCE:
    f_ = flag.astype(float)
    H, M = float((w_all * f_)[pm].sum()), float((w_all * (1 - f_))[pm].sum())
    FA, CN = float((w_all * f_)[lo_s & av].sum()), float((w_all * (1 - f_))[lo_s & av].sum())
    LOW_ALL = float(w_all[lo_s].sum())
    LOW_MISSING = float(w_all[lo_s & ~av].sum())
    POFD_ANSWERED = FA / (FA + CN) if FA + CN else np.nan
    POFD_MISSING_QUIET = FA / LOW_ALL if LOW_ALL else np.nan
    POFD_MISSING_ALARM = (FA + LOW_MISSING) / LOW_ALL if LOW_ALL else np.nan
    POD_ = H / (H + M) if H + M else np.nan
    over = (dprim[c] > dprim.max_neighbor + 1e-9) if c in dprim and c != "det_flag" else None
    hid, cl = pm & (dprim.max_neighbor < USG), lo_s & (dprim.max_neighbor < USG)

    def _share(msk):
        mm = msk & av
        return float((w_all * over.astype(float))[mm].sum() / w_all[mm].sum()) if over is not None and mm.any() else np.nan
    cont_rows.append({"method": c, "weighted_hits": H, "weighted_misses": M, "weighted_false_alarms": FA,
                      "weighted_correct_negatives": CN,
                      "POD": H / (H + M) if H + M else np.nan, "FAR": FA / (H + FA) if H + FA else np.nan,
                      "success_ratio": H / (H + FA) if H + FA else np.nan,
                      "CSI": H / (H + M + FA) if H + M + FA else np.nan,
                      "F1": 2 * H / (2 * H + M + FA) if H + M + FA else np.nan,
                      "frequency_bias": (H + FA) / (H + M) if H + M else np.nan,
                      # v18 missing-answer scenarios for every false-alarm-based metric. "quiet" = an unavailable
                      # answer on a smoke-supported low day raises no alarm (the values above); "alarm" = it
                      # counts as a false alarm. Scenarios, not intervals; the primary miss endpoint is unchanged.
                      "high_answer_coverage": float(w_all[pm & av].sum() / w_all[pm].sum()) if w_all[pm].sum() else np.nan,
                      "success_ratio_if_missing_low_answers_quiet": H / (H + FA) if H + FA else np.nan,
                      "success_ratio_if_missing_low_answers_alarm": H / (H + FA + LOW_MISSING) if H + FA + LOW_MISSING else np.nan,
                      "CSI_if_missing_low_answers_quiet": H / (H + M + FA) if H + M + FA else np.nan,
                      "CSI_if_missing_low_answers_alarm": H / (H + M + FA + LOW_MISSING) if H + M + FA + LOW_MISSING else np.nan,
                      "F1_if_missing_low_answers_quiet": 2 * H / (2 * H + M + FA) if H + M + FA else np.nan,
                      "F1_if_missing_low_answers_alarm": 2 * H / (2 * H + M + FA + LOW_MISSING) if H + M + FA + LOW_MISSING else np.nan,
                      "frequency_bias_if_missing_low_answers_quiet": (H + FA) / (H + M) if H + M else np.nan,
                      "frequency_bias_if_missing_low_answers_alarm": (H + FA + LOW_MISSING) / (H + M) if H + M else np.nan,
                      "POFD": POFD_ANSWERED,  # backward-compatible alias: conditional on answered smoke-supported lows
                      "POFD_answered_low": POFD_ANSWERED,
                      "POFD_if_missing_low_answers_quiet": POFD_MISSING_QUIET,
                      "POFD_if_missing_low_answers_alarm": POFD_MISSING_ALARM,
                      "low_answer_coverage": (FA + CN) / LOW_ALL if LOW_ALL else np.nan,
                      "weighted_missing_smoke_low_days": LOW_MISSING,
                      "peirce_skill": (POD_ - POFD_ANSWERED) if np.isfinite(POD_) and np.isfinite(POFD_ANSWERED) else np.nan,
                      "peirce_skill_answered_low": (POD_ - POFD_ANSWERED) if np.isfinite(POD_) and np.isfinite(POFD_ANSWERED) else np.nan,
                      # v18.1: FAR and Peirce under the same missing-low scenarios (unavailable high days stay misses)
                      "FAR_if_missing_low_answers_quiet": FA / (H + FA) if H + FA else np.nan,
                      "FAR_if_missing_low_answers_alarm": (FA + LOW_MISSING) / (H + FA + LOW_MISSING) if H + FA + LOW_MISSING else np.nan,
                      "peirce_skill_if_missing_low_answers_quiet": (POD_ - POFD_MISSING_QUIET) if np.isfinite(POD_) and np.isfinite(POFD_MISSING_QUIET) else np.nan,
                      "peirce_skill_if_missing_low_answers_alarm": (POD_ - POFD_MISSING_ALARM) if np.isfinite(POD_) and np.isfinite(POFD_MISSING_ALARM) else np.nan,
                      # SEDI is shown on answered low days; the two additional values are missingness scenarios,
                      # not confidence intervals. Undefined when POD or POFD is 0 or 1.
                      "SEDI": sedi(POD_, POFD_ANSWERED),  # backward-compatible alias, answered low days only
                      "SEDI_answered_low": sedi(POD_, POFD_ANSWERED),
                      "SEDI_if_missing_low_answers_quiet": sedi(POD_, POFD_MISSING_QUIET),
                      "SEDI_if_missing_low_answers_alarm": sedi(POD_, POFD_MISSING_ALARM),
                      "exceeds_max_neighbor_hidden_high": _share(hid),
                      "exceeds_max_neighbor_ceiling_low": _share(cl),
                      "exceeds_max_neighbor_all": _share(pd.Series(True, index=dprim.index)),
                      "note": ("pooled site-day level, design-weighted (frame totals); descriptive. SEDI and "
                              "POFD_answered_low are conditional on answered low days; missing-low scenarios are "
                              "reported separately and are not confidence intervals")})
cont = pd.DataFrame(cont_rows)
cont.loc[cont.method == "always_usg_reference", "note"] = (
    "REFERENCE, not a method: flags every site-day as 35.5-threshold-high; zero misses at the price of "
    "flagging every smoke-supported low day")
cont.to_csv(a.out.replace(".csv", "_contingency.csv"), index=False)

# ---------- v17 strata (descriptive): smoke density and nearest-neighbor distance ----------
# McGuire et al. (2026, JGR Atmospheres, doi 10.1029/2026JD046306) find regional-smoke PM2.5 correlation
# falls off within kilometres, so results are shown by nearest-neighbor distance as well as by HMS density.
# Pooled, design-weighted, no tests: these rows describe where methods fail; they are not endpoints.
DIST_BANDS = [(0, 25), (25, 50), (50, 100), (100, 1e9)]
strata_rows = []
_nn = dprim["nearest_neighbor_km"] if "nearest_neighbor_km" in dprim else pd.Series(np.nan, index=dprim.index)
_groups = [("hms_plume", p_, dprim.hms_plume == p_) for p_ in ("Medium", "Heavy")]
_groups += [("nearest_neighbor_km", f"{lo_:g}-{hi_:g}" if hi_ < 1e9 else f">={lo_:g}", (_nn >= lo_) & (_nn < hi_))
            for lo_, hi_ in DIST_BANDS]
for gname, glabel, gmask in _groups:
    for c in conds:
        flag_, av_ = (dprim[c] >= USG).astype(float), dprim[c].notna()
        hi_m, lo_m = gmask & pm, gmask & lo_s
        low_total_w = float(w_all[lo_m].sum())
        low_answered_w = float(w_all[lo_m & av_].sum())
        low_false_alarm_w = float((w_all * flag_)[lo_m & av_].sum())
        low_missing_w = float(w_all[lo_m & ~av_].sum())
        answered_far = low_false_alarm_w / low_answered_w if low_answered_w else np.nan
        strata_rows.append({"stratum_variable": gname, "stratum": glabel, "method": c,
                            "smoke_usg_site_days": int(hi_m.sum()), "smoke_low_site_days": int(lo_m.sum()),
                            # v18: design-weighted denominators and answer coverage beside the raw counts
                            "weighted_smoke_usg": float(w_all[hi_m].sum()), "weighted_smoke_low": low_total_w,
                            "high_answer_coverage": float(w_all[hi_m & av_].sum() / w_all[hi_m].sum()) if w_all[hi_m].sum() else np.nan,
                            "low_answer_coverage": low_answered_w / low_total_w if low_total_w else np.nan,
                            "miss_rate": (1 - wrate(dprim, hi_m, flag_.where(av_, 0.0), "pooled")) if hi_m.any() else np.nan,
                            # Keep the complete-case rate, then show both all-missing-low endpoints.
                            "weighted_smoke_low_false_alarms": low_false_alarm_w,
                            "weighted_missing_smoke_low": low_missing_w,
                            "false_alarm_rate": answered_far,  # backward-compatible answered-low alias
                            "false_alarm_rate_answered_low": answered_far,
                            "false_alarm_rate_if_missing_low_answers_quiet": (
                                low_false_alarm_w / low_total_w if low_total_w else np.nan),
                            "false_alarm_rate_if_missing_low_answers_alarm": (
                                (low_false_alarm_w + low_missing_w) / low_total_w if low_total_w else np.nan),
                            "note": ("pooled design-weighted, NOT family-weighted; descriptive only, not a primary result; "
                                     "unavailable high-day answers count as misses; low-day false-alarm rates include "
                                     "answered-only and all-missing-quiet/all-missing-alarm scenarios")})
pd.DataFrame(strata_rows).to_csv(a.out.replace(".csv", "_strata.csv"), index=False)
if "idw" in set(cont.method) and (cont.loc[cont.method == "idw", "exceeds_max_neighbor_all"].fillna(0) > 0).any():
    sys.exit("REFUSED: IDW exceeded the highest neighbor on some site-day; the IDW arithmetic is broken")

# ---------- per-unit table (v11): every family's own difference, for the dot plot ----------
if det_b is not None and len(d_u):
    g_ = dprim[pm].groupby("cluster")
    units_tbl = pd.DataFrame({"smoke_usg_days": g_.size(),
                              "arm_b_miss_rate": unit_differences(dprim, pm, 1 - det_b, 0 * det_b, weight=WT),
                              "idw_miss_rate": unit_differences(dprim, pm, 1 - det_i, 0 * det_i, weight=WT),
                              "difference": d_u, "leave_out_mean": pd.Series(infl, index=d_u.index)})
    units_tbl.rename_axis(UNIT).reset_index().round(4).to_csv(a.out.replace(".csv", "_units.csv"), index=False)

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

# ---------- v18.3 extreme-value calibration (descriptive; ChatGPT Dec 12 audit) ----------
# Do errors grow as the reference gets more extreme? Bins are the official EPA 24-hour PM2.5 AQI category
# breakpoints in force since May 6, 2024 (89 FR 16202), fixed before any AI output, never chosen from results.
# Rows are site-days of this run, design-weighted where weights exist; NOT family-weighted, NOT a hypothesis
# test. Unavailable answers are counted, never imputed, and the error columns describe answered site-days only.
# Left-closed at each category's first value: trunc(x, 1) >= b exactly when x >= b, so these edges reproduce
# EPA's one-decimal truncation and agree with the primary 35.5 rule (see analysis_plan threshold_rounding).
AQI_EDGES = [-np.inf, 9.1, 35.5, 55.5, 125.5, 225.5, np.inf]
AQI_LABELS = ["Good <=9.0", "Moderate 9.1-35.4", "USG 35.5-55.4", "Unhealthy 55.5-125.4",
              "Very unhealthy 125.5-225.4", "Hazardous >=225.5"]


def aqi_cat(x):
    return pd.cut(x, AQI_EDGES, labels=range(len(AQI_LABELS)), right=False).astype(float)


cal = []
t_cat = aqi_cat(df.truth_pm25)
W_CAL = (pd.to_numeric(df["design_weight"], errors="coerce").fillna(1.0) if "design_weight" in df
         else pd.Series(1.0, index=df.index))
for k, lab in enumerate(AQI_LABELS):
    m = t_cat == k
    if not m.any():
        continue
    for c in conds:
        v, t, w = df.loc[m, c], df.loc[m, "truth_pm25"], W_CAL[m]
        av = v.notna()
        e_cat, err, wa = aqi_cat(v[av]), v[av] - t[av], w[av]

        def wmean(x, wa=wa):
            return float((x * wa).sum() / wa.sum()) if wa.sum() > 0 else np.nan
        cal.append({"truth_aqi_category": lab, "method": c, "n_site_days": int(m.sum()),
                    "weighted_site_days": float(w.sum()), "answered_share": float(wa.sum() / w.sum()),
                    "mean_signed_error": wmean(err), "median_signed_error": float(err.median()) if av.any() else np.nan,
                    "mean_absolute_error": wmean(err.abs()),
                    "median_ratio_estimate_to_reference": float((v[av] / t[av]).median()) if av.any() else np.nan,
                    "same_category_share": wmean((e_cat == k).astype(float)),
                    "lower_category_share": wmean((e_cat < k).astype(float)),
                    "higher_category_share": wmean((e_cat > k).astype(float)),
                    "note": "descriptive; EPA 2024 AQI breakpoints fixed in advance; answered site-days only for "
                            "errors and categories; design-weighted, not family-weighted"})
pd.DataFrame(cal).round(4).to_csv(a.out.replace(".csv", "_calibration.csv"), index=False)

n_usg = int(usg.sum())
print(f"unit: {UNIT} (equal weight) | all: {n_usg} threshold-high / {len(df) - n_usg} below-line site-days, {n_cl_a} units | "
      f"primary population {POP['regions']} months {POP['months']}"
      + (f" eligible={ELIG}" if ELIG else "") + f": {len(dprim)} site-days, {n_cl_p} units, "
      f"{int(pm.sum())} smoke-supported threshold-high in {len(d_u)} units\n")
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
      f"({ir['units_nonzero_net']} with a nonzero net difference, {ir['units_any_disagreement']} with any "
      f"disagreement; AI recovered {recov} and lost {loss} days vs IDW; sign-flip p {p_flip:.3f}, "
      f"{'exact' if (np.abs(d_u.values) > 1e-12).sum() <= 20 else 'Monte Carlo'}); "
      f"t 95% [{t95[0]:.4f}, {t95[1]:.4f}], "
      f"bootstrap 95% [{pr.ci95_low:.4f}, {pr.ci95_high:.4f}]; leave-one-unit-out range "
      f"[{ir['loo_min']:.4f}, {ir['loo_max']:.4f}]; distribution-free family Hoeffding 95% "
      f"[{ir['hoeffding_ci95'][0]:.4f}, {ir['hoeffding_ci95'][1]:.4f}] (assumes independent families; conservative)"
      + (f"; finite-frame Taylor 95% [{FF[0]:.4f}, {FF[1]:.4f}] (approximate; {FF[2]} single-row and {FF[3]} "
         f"zero-spread sampled cells); paired conservative frame bound ±{FHW[0]:.4f}" if np.isfinite(FF[0]) else "")
      + (f"; frame estimator used: {FRAME_USED}" + (f" ({DEVIATION})" if DEVIATION else "") if HAS_CELLS else "")
      + (f"; arm_b repeats straddle 35.5 on {UNSTABLE:.1%} of smoke-supported threshold-high site-days (generation "
         f"variation the frame bound leaves out)" if np.isfinite(UNSTABLE) else "")
      + (f"; known-frame estimate {kf_est:+.4f} ±{KHW[0]:.4f} (AI {ir['known_frame_ai_rate']:.4f} minus exact frame "
         f"IDW {ir['known_frame_idw_rate']:.4f})" if KF_OK else "")
      + (f"; single-repeat estimates range [{REP_RANGE[0]:+.4f}, {REP_RANGE[1]:+.4f}] (generation variability)"
         if np.isfinite(REP_RANGE[0]) else ""))
print("\nRecovery matrix vs IDW (primary population, counts):")
print(rec.to_string(index=False))
print("\nCeiling diagnostic (counts; IDW cannot flag a day whose neighbors all read below 35.5):")
print(ceil.to_string(index=False))
print("\nForecast-verification view (v14; pooled, design-weighted, descriptive) and the ceiling mechanism:")
print(cont.drop(columns=["note"]).round(4).to_string(index=False))
print(f"\nAI answers above 1,000 ug/m3 (kept as given, v12 policy): {len(OOR)}"
      + (f" -> {OOR.groupby('generation_condition').size().to_dict()}" if len(OOR) else ""))
print(f"\nPRIMARY VERDICT: {verdict}")
print("\nRun-to-run SD of AI values (median across targets):")
print(spread.groupby(level=0).median().round(2).to_string())
