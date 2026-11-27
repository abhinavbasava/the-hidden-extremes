"""Step 13: write the analysis plan and freeze it (with the comparator predictions,
the prompts and the raw EPA archive hashes) BEFORE any AI generation. v9.

PRIMARY POPULATION (defined once, here; 10_score.py enforces it from the plan):
Western states, adjudicated wildfire-smoke episodes, ALL months; May-October
and July-October as pre-specified season sensitivities. PROPOSED, for the team
to confirm by Dec 15. Why no calendar window in v9: on 2018-2020 West
smoke-supported USG+ days, November (238, the 2018 Camp Fire) outnumbers July
(78), and the one confirmatory candidate outside May-October (E029, Jan 7-10,
2025, California) matches the dates of the Los Angeles fires. Adjudication, not
a calendar, should decide whether smoke is wildfire smoke. The pilot plan sets
no eligibility column (the 2020 pilot has no adjudicated episodes); the
confirmatory plan sets eligibility_column = "adjudicated_wildfire".

INFERENCE (v9): the estimand is the mean over analysis units of the within-unit
paired miss-rate difference (equal unit weight). Unit: region x date in the
pilot; adjudicated smoke-event family in the confirmatory study, with episode
and site-day weighting as sensitivity estimands. Primary interval: the unit t
interval, chosen by 15_inference_simulation.py before any AI output (worst-case
coverage 0.90-0.92 vs 0.84-0.89 for the bootstrap variants at 17-24 families);
percentile and studentized bootstraps are reported as sensitivity. The guard
also needs 5+ units where AI and IDW differ and nonzero spread.

EQUIVALENCE (v8, after the ChatGPT v7 audit): Q2 is reported at TWO pre-declared
bounds, +/-5 and +/-9 percentage points, and neither is a safety claim. v9 fixes
both as constants: changing the season does not re-derive them (the instrument
rate is reported for each window as context only).
  9 points: a fixed tolerance. v7-v8 tied it to an 8.9% instrument rate; v9
     found that a third of those "pairs" were raw and corrected streams of one
     Teledyne T640X. Between separate FRM/FEM monitors (West, July-October,
     2018-2020) the second reads below 35.5 on 12.6% of days the first reads USG+.
     The bound stays at 9 (not widened after the fact), so it is now stricter
     than measured instrument disagreement.
     That is a conditional disagreement rate between instruments. It is NOT the
     same quantity as an acceptable gap between two estimation methods' miss
     rates, so v8 drops the v7 wording "within measurement noise".
  5 points: a stricter bound, about a 30% relative increase on IDW's historical
     site-day miss rate (16.7%).
The AI-to-IDW ratio of miss rates is reported beside every difference, so a gap
of 8 points on a base of 17% (a 47% relative increase) is visible as such.
EPA uses collocated monitors to measure precision (40 CFR Part 58, Appendix A),
not to set tolerances between algorithms. Our pairs are any two FRM/FEM POCs at
one site; most mix technologies (filter vs continuous), and we do NOT claim they
are the designated QA collocated pairs. Same-method and mixed-method pairs are
reported separately.

INFERENCE GUARD (v8, extended in v9): Q1 and Q2 are stated only if at least 20
units contribute smoke-supported USG+ days, at least 5 of them show any AI-IDW
difference, fewer than 5% of bootstrap draws are empty and the spread is
nonzero; otherwise the scorer prints "descriptive only".
Percentile cluster bootstraps under-cover with few clusters (Cameron and Miller,
2015). The 2020 pilot has 13 such clusters, so its verdict is descriptive by
design; the confirmatory list has 46 West July-October episodes.

Computation (pre-2021 data only, the same QC as 01_site_days.py): every site-day
with 2+ POCs; for each ordered pair (A, B), among days A >= 35.5, the share B <
35.5. Also cluster-weighted (each region x date counts equally), because the
confirmatory analysis weights episodes equally.

Change log: Nov 25 draft margin 14 points (all regions), switched to 9 (primary
population) before any AI output; v8 adds the 5-point bound, removes the
measurement-noise claim, records monitor methods, adds the inference guard and
raw-archive hashes. No AI output existed at any of these changes.

Outputs: collocated_disagreement.csv, raw_sources_manifest.csv, analysis_plan.json,
and evaluation_manifest.json (now freezing the scoring key, the plan, the
comparator predictions and the raw-source manifest).

Usage: python 13_freeze_plan.py daily_88101_2018.csv daily_88101_2019.csv daily_88101_2020.csv
           --comparator comparator_predictions.csv [--eval-manifest evaluation_manifest.json]
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("daily", nargs="+")
ap.add_argument("--comparator", required=True)
ap.add_argument("--eval-manifest", default="evaluation_manifest.json")
ap.add_argument("--prompts", default="prompts.jsonl")
ap.add_argument("--simulation", default="inference_simulation.csv")
a = ap.parse_args()
USG, BOUNDS, MIN_UNITS, MIN_DISCORDANT, MAX_EMPTY_DRAWS = 35.5, [5, 9], 20, 5, 0.05
PRIMARY = {"regions": ["West"], "months": list(range(1, 13)), "eligibility_column": None,
           "confirmatory_eligibility_column": "adjudicated_wildfire",
           "season_sensitivities": {"May-October": [5, 6, 7, 8, 9, 10], "July-October": [7, 8, 9, 10]},
           "status": "PROPOSED: confirm or change by Dec 15"}
INFERENCE = {"analysis_unit": "cluster", "confirmatory_unit": "family_id",
             "estimand": "mean over units of the within-unit paired miss-rate difference (arm_b minus IDW)",
             "primary_method": "unit_t",
             "sensitivity_methods": ["percentile_bootstrap", "bootstrap-t (15_inference_simulation.py)"],
             "sensitivity_estimands": ["episode_id, equal weight", "site-day pooled"],
             "guard": {"min_units": MIN_UNITS, "min_discordant_units": MIN_DISCORDANT,
                       "max_share_empty_bootstrap_draws": MAX_EMPTY_DRAWS},
             "influence": "leave-one-unit-out; FRAGILE flag if dropping one unit changes Q1",
             "basis": "15_inference_simulation.py coverage study; Cameron and Miller (2015); MacKinnon, Nielsen and Webb (2023)"}
STATES = {"California": "West", "Oregon": "West", "Washington": "West", "Idaho": "West", "Montana": "West",
          "Nevada": "West", "Utah": "West", "Arizona": "West", "New Mexico": "West", "Colorado": "West",
          "North Carolina": "Southeast", "Virginia": "Southeast", "South Carolina": "Southeast",
          "Tennessee": "Southeast", "Georgia": "Southeast"}
cols = ["State Code", "County Code", "Site Num", "POC", "Sample Duration", "Date Local", "Event Type",
        "Observation Percent", "Arithmetic Mean", "State Name", "Method Code", "Method Name"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------- raw archive provenance ----------
raw = []
for path in a.daily:
    year = os.path.basename(path).split("_")[-1][:4]
    assert int(year) <= 2020, "pre-2021 only"
    url = f"https://aqs.epa.gov/aqsweb/airdata/daily_88101_{year}.zip"
    zp = path[:-4] + ".zip"
    if os.path.exists(zp):
        raw.append({"file": os.path.basename(zp), "url": url, "sha256": sha(zp), "role": "archive as downloaded"})
    raw.append({"file": os.path.basename(path), "url": f"extracted from {url}", "sha256": sha(path),
                "role": "extracted CSV read by 01_site_days.py and 13_freeze_plan.py"})
pd.DataFrame(raw).to_csv("raw_sources_manifest.csv", index=False)

# ---------- collocated FRM/FEM pairs ----------
frames = []
for path in a.daily:
    d = pd.read_csv(path, usecols=cols, low_memory=False)
    d = d[d["State Name"].isin(STATES)]
    d = d[d["Sample Duration"].isin(["24 HOUR", "24-HR BLK AVG"])]
    d = d[d["Event Type"].fillna("None") != "Excluded"]
    d = d[d["Observation Percent"] >= 75]
    d["site"] = (d["State Code"].astype(str).str.zfill(2) + "-" + d["County Code"].astype(str).str.zfill(3)
                 + "-" + d["Site Num"].astype(str).str.zfill(4))
    frames.append(d.groupby(["site", "Date Local", "POC"]).agg(
        pm=("Arithmetic Mean", "mean"), state=("State Name", "first"), method=("Method Code", "first"),
        method_name=("Method Name", "first")).reset_index())
p = pd.concat(frames)
p["n"] = p.groupby(["site", "Date Local"]).POC.transform("nunique")
p = p[p.n >= 2]
pairs = p.merge(p, on=["site", "Date Local"], suffixes=("_a", "_b"))
pairs = pairs[pairs.POC_a != pairs.POC_b]
# v9: AQS reports the Teledyne T640/T640X twice, raw (method 236/238) and corrected
# (736/738), under separate POCs. Those are one instrument, not two monitors.
strip = lambda n: re.sub(r"\s*\(Corrected\)", "", str(n))  # noqa: E731
pairs["same_instrument_streams"] = ((pairs.method_name_a.map(strip) == pairs.method_name_b.map(strip))
                                    & (pairs.method_name_a.str.contains("Corrected")
                                       != pairs.method_name_b.str.contains("Corrected")))

pairs["region"] = pairs.state_a.map(STATES)
pairs["month"] = pd.to_datetime(pairs["Date Local"]).dt.month
pairs["median_pair"] = (pairs.pm_a + pairs.pm_b) / 2
pairs["same_method"] = pairs.method_a == pairs.method_b
pairs["cluster"] = pairs.region + "|" + pairs["Date Local"]
streams = pairs[pairs.same_instrument_streams & (pairs.pm_a >= USG)]
pairs = pairs[~pairs.same_instrument_streams]
base = pairs[pairs.pm_a >= USG]
prim = base[base.region.isin(PRIMARY["regions"]) & base.month.isin([7, 8, 9, 10])]  # instrument context window


def summary(name, d, weighting="ordered pair"):
    miss = (d.pm_b < USG).astype(float)
    rate = float(miss.groupby(d.cluster).mean().mean()) if weighting == "cluster" else float(miss.mean())
    return {"subset": name, "weighting": weighting, "ordered_pairs_A_usg": len(d),
            "site_days": d[["site", "Date Local"]].drop_duplicates().shape[0], "clusters": d.cluster.nunique(),
            "B_misses": int(miss.sum()), "instrument_miss_rate": rate}


rows = [summary("all collocated USG+ (A >= 35.5)", base),
        summary("West, July-October (bound context)", prim),
        summary("West, July-October, each region x date counts equally", prim, "cluster"),
        summary("West, July-October, same method code (closest to QA precision pairs)", prim[prim.same_method]),
        summary("West, July-October, different method codes", prim[~prim.same_method]),
        summary("West, May-October", base[(base.region == "West") & base.month.between(5, 10)]),
        summary("West, all months", base[base.region == "West"]),
        summary("Southeast", base[base.region == "Southeast"]),
        summary("EXCLUDED: raw vs corrected streams of one instrument (all regions)", streams),
        summary("pair median 35.5-55.4 (near the line)", base[base.median_pair.between(USG, 55.4)])]
dis = pd.DataFrame(rows)
dis.to_csv("collocated_disagreement.csv", index=False)
print(dis.round(4).to_string(index=False))
mix = prim.groupby(["method_name_a", "method_name_b"]).size().sort_values(ascending=False).head(5)
print("\nMost common method pairs in the primary population:\n" + mix.to_string())
rate = float(dis.iloc[1].instrument_miss_rate)
bounds = BOUNDS
print(f"\nIndependent-monitor disagreement (West, July-October) {rate:.4f}; Q2 bounds fixed at {bounds} points")

plan = {
    "thresholds": {"usg": 35.5, "unhealthy": 55.5},
    "primary_population": PRIMARY,
    "inference": INFERENCE,
    "ceiling_diagnostic": ("exploratory, input-known: misses and false alarms split by whether every neighbor "
                           "reads below 35.5 (IDW cannot flag those days) or at least one reads at or above it"),
    "threshold_rounding": ("raw daily means compared with 35.5; EPA's one-decimal truncation cannot change this "
                           "call, because trunc(x) >= 35.5 exactly when x >= 35.5"),
    "primary": {"contrast": "arm_b - idw", "metric": "miss_usg_smoke",
                "hypothesis": "directional: AI misses more",
                "difference_test": "two-sided 95% bootstrap interval excludes 0",
                "equivalence_test": f"90% bootstrap interval inside +/-bound, reported for each of {bounds} points",
                "also_reported": "ratio of miss rates (condition / IDW)"},
    "key_secondary": [{"contrast": "arm_n_masked - idw", "why": "identical information (fair test)"},
                      {"contrast": "arm_b - ctx_reg", "why": "AI vs conventional model with similar information"}],
    "exploratory": ["arm_a - idw", "environment effect", "identifier effect", "INTERACTION", "ctx_reg - idw",
                    "failure analysis", "compression slope", "all secondary metrics",
                    "everything in the all-regions-and-months view"],
    "equivalence_margins": [b / 100 for b in bounds],
    "equivalence_margin_basis": {
        "5": "stricter bound: about a 30% relative increase on IDW's historical site-day miss rate (16.7%)",
        "9": ("pre-declared sensitivity tolerance, fixed before any AI output. v7-v8 derived it from an "
              "8.9% instrument rate that wrongly counted raw and corrected T640X streams as two monitors; "
              f"between separate FRM/FEM monitors the West July-October rate is {rate:.4f}. The bound was not "
              "widened to match, so 9 is stricter than measured instrument disagreement. No safety or "
              "measurement-noise claim")},
    "weighting": "cluster (pilot: region x date; confirmatory: adjudicated smoke episode), equal weight per cluster",
    "bootstrap": {"draws": 2000, "seed": 2026, "resample": "clusters with replacement, each draw relabeled"},
    "availability": "a target x condition counts only if >= 2 of 3 repeats parse; value = median",
    "missing_values": "unavailable on a USG+ day = miss; on a below-line day reported separately",
    "negative_readings": "EPA values kept as measured (may be slightly negative); AI values must be >= 0 to parse",
    "validation_language": "the 2018-2020 comparator results are model-selection validation, not an independent test",
}
here = os.path.dirname(os.path.abspath(a.comparator))
cm = os.path.join(here, "comparator_model.json")
if os.path.exists(cm):
    m = json.load(open(cm))
    plan["comparator"] = {"selected_variant": m["selected_variant"], "selection_rule": m["selection_rule"],
                          "lowest_mae_variant": m.get("lowest_mae_variant"),
                          "final_train_years": m["final_train_years"], "validation_years": m["validation_years"],
                          "disclosure": ("unweighted fit on a sample enriched for USG+ and smoky days: deliberate; it "
                                         "shifts estimates upward, trading calibration for detection")}
    sens = os.path.join(here, "comparator_sensitivity.csv")
    if os.path.exists(sens):
        plan["comparator"]["sensitivity_sha256"] = sha(sens)
if os.path.exists(a.simulation):
    plan["inference"]["simulation_sha256"] = sha(a.simulation)
json.dump(plan, open("analysis_plan.json", "w"), indent=2)
em = json.load(open(a.eval_manifest))
em.update({"analysis_plan_sha256": sha("analysis_plan.json"), "comparator_predictions_sha256": sha(a.comparator),
           "raw_sources_manifest_sha256": sha("raw_sources_manifest.csv"), "prompts_sha256": sha(a.prompts),
           "plan_frozen_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
json.dump(em, open(a.eval_manifest, "w"), indent=2)
print("analysis_plan.json written; the evaluation manifest freezes the key, plan, comparator predictions and raw sources.")
