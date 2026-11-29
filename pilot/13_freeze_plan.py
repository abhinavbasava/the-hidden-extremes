"""Step 13: write the analysis plan and freeze it (with the comparator predictions,
the prompts and the raw EPA archive hashes) BEFORE any AI generation. v11.

v11 (after the ChatGPT v10 audit): the plan now fixes the generation settings
(provider, exact model snapshot, temperature, max tokens, repeats, order seed,
generator hash) and the hash of PROTOCOL_APPROVAL.md; --mode confirmatory
refuses unless every setting is fixed and the record says "approved". Q2 is a
descriptive sensitivity only; Q1 carries a stated assumption and a tipping
point (16_rare_effect_stress.py); ceiling recovery is a key secondary;
episode-level sensitivity intervals cluster on families.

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

INFERENCE (v10): the estimand is the mean over analysis units of the
within-unit paired miss-rate difference (equal unit weight). Unit: region x
date in the pilot; adjudicated smoke-event family in the confirmatory study,
with episode and site-day weighting as sensitivity estimands.
  Q1 (does AI miss more?): the 95% unit t interval excludes 0 AND the exact
     sign-flip test gives p < 0.05. Worst simulated false-positive rate with no
     true difference: 4.0%.
  Q2 (is the gap within 5 / 9 points?): the 98% studentized bootstrap interval
     sits inside the bound. v9 used a 90% interval; v10's simulation, with the
     scenario calibrated so the true gap sits exactly at the bound, showed that
     rule falsely claiming equivalence in up to 18% of runs when AI misses on
     the same days as IDW. The 98% bootstrap-t holds 2.4-3.2%, and it can
     rarely succeed with 22-23 families (about 3% at 5 points, 17% at 9 points
     with no true difference). We freeze the rule that holds its error rate and
     say so in advance.
  The published 95% interval is the unit t interval. Its simulated coverage of
  the realized difference ranges from 0.79 (AI and IDW failing on the same
  days, days clustered in blocks of 5) to 1.00; it is labeled "nominal 95%".
  Coverage of a population of possible smoke families falls to 0.74 (all
  months; 0.68 May-October) when the effect is rare and large, so the
  confirmatory claim is about these events, not smoke events in general.
The guard also needs 5+ units where AI and IDW differ and nonzero spread.

EQUIVALENCE (v8, after the ChatGPT v7 audit): Q2 is reported at TWO pre-declared
bounds, +/-5 and +/-9 percentage points, and neither is a safety claim. v9 fixes
both as constants: changing the season does not re-derive them (the instrument
rate is reported for each window as context only).
  9 points: a fixed tolerance, chosen before any AI output and not derived
     from data. History: v7-v8 tied it to an 8.9% instrument rate; v9 found
     that a third of those "pairs" were raw and corrected streams of one
     Teledyne T640X and reported 12.6%; the ChatGPT v9 audit then showed the
     same raw streams (method codes 236/238) were still in the data, and v10
     drops them before pairing. v10 rates (2018-2020, second monitor below 35.5
     when the first reads USG+): 11.6% West July-October, 8.3% of those on
     smoke-supported days, 8.1% West all months smoke-supported, and 21.5% when
     each region x date counts equally. The measured rate moves from 8% to 22%
     with the subset and the weighting, so it cannot justify any one bound, and
     v10 withdraws the v9 sentence "9 is stricter than measured instrument
     disagreement" (false for the smoke-supported subsets).
     Instrument disagreement is a conditional rate between instruments. It is
     NOT the same quantity as an acceptable gap between two estimation
     methods' miss rates, so v8 dropped the v7 wording "within measurement noise".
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
2015). The 2020 pilot has 31 region x date clusters but few smoke-supported
USG+ days, so treat its verdict as an engineering check. v10 confirmatory
candidates (West, eligible before adjudication): all months 52 episodes in 23
families (15 with 10+ site-days); May-October 51 in 22; July-October 46 in 17.
At 17 families the July-October sensitivity is below the 20-unit guard, so it
can only be descriptive.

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
import sys

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("daily", nargs="+")
ap.add_argument("--comparator", required=True)
ap.add_argument("--eval-manifest", default="evaluation_manifest.json")
ap.add_argument("--prompts", default="prompts.jsonl")
ap.add_argument("--simulation", default="inference_simulation.csv")
ap.add_argument("--hms-cache", default=None, help="folder of hms_smoke<YYYYMMDD>.zip files for the smoke-supported subset")
ap.add_argument("--stress", default="rare_effect_stress.csv")
# v11: generation settings the generator and scorer enforce. Leave unset for the engineering pilot;
# a confirmatory freeze refuses unless every one is fixed and PROTOCOL_APPROVAL.md says "approved".
ap.add_argument("--mode", choices=["engineering_pilot", "confirmatory"], default="engineering_pilot")
ap.add_argument("--provider", choices=["anthropic", "openai"], default=None)
ap.add_argument("--model", default=None, help="exact dated snapshot ID, never an alias")
ap.add_argument("--temperature", type=float, default=None)
ap.add_argument("--max-tokens", type=int, default=None)
ap.add_argument("--order-seed", type=int, default=None)
ap.add_argument("--approval", default=os.path.join("..", "PROTOCOL_APPROVAL.md"))
a = ap.parse_args()
USG, BOUNDS, MIN_UNITS, MIN_DISCORDANT, MAX_EMPTY_DRAWS = 35.5, [5, 9], 20, 5, 0.05
approval_status = "not approved"
if os.path.exists(a.approval):
    m_ = re.search(r"\*\*Status:\*\*\s*([^\n(]+)", open(a.approval).read())
    approval_status = m_.group(1).strip().lower() if m_ else "unreadable"
if a.mode == "confirmatory":
    missing = [k for k in ("provider", "model", "temperature", "max_tokens", "order_seed") if getattr(a, k) is None]
    if missing or approval_status != "approved":
        sys.exit(f"REFUSED: a confirmatory freeze needs every generation setting ({missing or 'ok'}) and "
                 f"PROTOCOL_APPROVAL.md status 'approved' (now {approval_status!r})")
    if re.search(r"(latest|preview)$", a.model or ""):
        sys.exit("REFUSED: give an exact dated model snapshot, not an alias")
PRIMARY = {"regions": ["West"], "months": list(range(1, 13)), "eligibility_column": None,
           "confirmatory_eligibility_column": "adjudicated_wildfire",
           "season_sensitivities": {"May-October": [5, 6, 7, 8, 9, 10], "July-October": [7, 8, 9, 10]},
           "status": "PROPOSED: confirm or change by Dec 15"}
INFERENCE = {"analysis_unit": "cluster", "confirmatory_unit": "family_id",
             "estimand": "mean over units of the within-unit paired miss-rate difference (arm_b minus IDW)",
             "primary_method": "unit_t",
             "q1_rule": ("detectable only if the primary interval excludes 0 AND the exact sign-flip randomization "
                         "test over units gives p < 0.05 (v10; a t test alone can pass with very few nonzero units)"),
             "q2_method": "bootstrap_t", "q2_interval_level": 0.98,
             "q2_basis": ("15_inference_simulation.py, v10: with the true gap exactly AT a bound and AI missing on "
                          "the same days as IDW plus a few more, a 90% t interval falsely showed equivalence in up "
                          "to 17.6% of runs (5 points) and 18.6% (9 points). Of nine method x level rules, only the "
                          "98% studentized bootstrap kept both at or below 5% (2.4% and 3.2%). Cost: with no true "
                          "difference it shows equivalence in about 3% of runs at 5 points and 17% at 9 points, "
                          "so a 'not shown' Q2 is the expected outcome and is not evidence of a gap"),
             "q1_basis": ("15_inference_simulation.py, v10: worst false-positive rate of the Q1 rule with no true "
                          "difference 4.0% (t interval plus sign-flip)"),
             "q1_assumption": ("v11: the 5% error rate assumes family differences are not dominated by rare, "
                               "extreme families the sample can miss. No test of a mean holds its error rate "
                               "for every distribution (Bahadur and Savage 1956; Romano 2004). Under adversarial "
                               "skewed mixtures with mean 0, 16_rare_effect_stress.py found false claims of "
                               "6-9% (independent misses) and 20% (AI and IDW missing the same days), against "
                               "3% for a symmetric control. Reported with every Q1 claim: the per-family dot "
                               "plot, the leave-one-out range and the tipping point"),
             "q1_tipping_point": ("number of unseen units at the most extreme possible difference (-1 or +1), "
                                  "and at the most extreme observed opposite-sign difference, that would put 0 "
                                  "back in the 95% interval; printed with the verdict"),
             "q2_role": ("v11: DESCRIPTIVE SENSITIVITY ONLY, never a headline or confirmatory claim. With the "
                         "true mean exactly at +5 points and 10% rare families, the 98% bootstrap-t falsely "
                         "showed equivalence in 12.8% of runs when AI and IDW miss the same days "
                         "(16_rare_effect_stress.py); ChatGPT's noiseless mixtures gave 8.6-9.5%; and with no "
                         "true difference it shows equivalence only 2.8% (5 pts) / 17.3% (9 pts) of the time"),
             "assumption_free_reference": ("Hoeffding's 95% bound for a mean of 23 values in [-1, 1] is "
                                           "+/-0.566: the width any interval would need without an assumption "
                                           "about how effects spread across families"),
             "sensitivity_methods": ["percentile_bootstrap", "bootstrap-t (15_inference_simulation.py)"],
             "sensitivity_estimands": ["episode_id, equal weight", "site-day pooled"],
             "sensitivity_units": ["episode_id"],
             "sensitivity_units_interval": ("v11: mean over episodes; interval clustered on the confirmatory "
                                            "unit (family), t on families - 1 df, because episodes in one "
                                            "family share a smoke event"),
             "guard": {"min_units": MIN_UNITS, "min_discordant_units": MIN_DISCORDANT,
                       "max_share_empty_bootstrap_draws": MAX_EMPTY_DRAWS},
             "influence": "leave-one-unit-out; FRAGILE flag if dropping one unit changes Q1 or Q2",
             "basis": "15_inference_simulation.py coverage study; Cameron and Miller (2015); MacKinnon, Nielsen and Webb (2023)"}
STATES = {"California": "West", "Oregon": "West", "Washington": "West", "Idaho": "West", "Montana": "West",
          "Nevada": "West", "Utah": "West", "Arizona": "West", "New Mexico": "West", "Colorado": "West",
          "North Carolina": "Southeast", "Virginia": "Southeast", "South Carolina": "Southeast",
          "Tennessee": "Southeast", "Georgia": "Southeast"}
cols = ["State Code", "County Code", "Site Num", "POC", "Sample Duration", "Date Local", "Event Type",
        "Observation Percent", "Arithmetic Mean", "State Name", "Method Code", "Method Name", "Latitude", "Longitude"]
EXCLUDED_METHODS = {236, 238}  # original T640/T640X streams; same rule as 01_site_days.py (v10)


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
    d = d[~pd.to_numeric(d["Method Code"], errors="coerce").isin(EXCLUDED_METHODS)]
    d["site"] = (d["State Code"].astype(str).str.zfill(2) + "-" + d["County Code"].astype(str).str.zfill(3)
                 + "-" + d["Site Num"].astype(str).str.zfill(4))
    frames.append(d.groupby(["site", "Date Local", "POC"]).agg(
        pm=("Arithmetic Mean", "median"), state=("State Name", "first"), method=("Method Code", "first"),
        method_name=("Method Name", "first"), lat=("Latitude", "first"), lon=("Longitude", "first")).reset_index())
p = pd.concat(frames)
p["n"] = p.groupby(["site", "Date Local"]).POC.transform("nunique")
p = p[p.n >= 2]
pairs = p.merge(p.drop(columns=["lat", "lon"]), on=["site", "Date Local"], suffixes=("_a", "_b"))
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
assert streams.empty, "236/238 rows survived; the v10 exclusion should leave no raw-vs-corrected pairs"
pairs = pairs[~pairs.same_instrument_streams]
base = pairs[pairs.pm_a >= USG].copy()
base["smoke"] = False
if a.hms_cache:  # v10: smoke-supported subset (Medium/Heavy HMS plume over the site that day)
    import geopandas as gpd
    import zipfile
    RANKS = {"Light": 1, "Medium": 2, "Heavy": 3}
    for date, g in base.groupby("Date Local"):
        zp = os.path.join(a.hms_cache, f"hms_smoke{date.replace('-', '')}.zip")
        if not os.path.exists(zp):
            continue
        with zipfile.ZipFile(zp) as z:
            shp = [n for n in z.namelist() if n.endswith(".shp")][0]
        hm = gpd.read_file(f"zip://{zp}!{shp}")
        hm = (hm.set_crs(4326) if hm.crs is None else hm).to_crs(4326)
        hm = hm.assign(rank=[RANKS.get(str(v).strip().title(), 1) for v in hm["Density"]])[["rank", "geometry"]]
        pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(g.lon, g.lat), crs=4326, index=g.index)
        j = gpd.sjoin(pts, hm, predicate="within", how="left").groupby(level=0)["rank"].max()
        base.loc[j.index, "smoke"] = j.fillna(0) >= 2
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
        summary("West, July-October, smoke-supported (Medium/Heavy HMS over the site)", prim[prim.smoke]),
        summary("West, all months, smoke-supported", base[(base.region == "West") & base.smoke]),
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
                "difference_test": "two-sided 95% unit t interval excludes 0 and exact sign-flip p < 0.05",
                "equivalence_test": (f"98% studentized (bootstrap-t) unit interval inside +/-bound, reported for "
                                     f"each of {bounds} points; level chosen by simulation so the worst "
                                     "false-equivalence rate at the bound stays <= 5% (inference.q2_basis)"),
                "also_reported": "ratio of miss rates (condition / IDW)"},
    "key_secondary": [{"contrast": "arm_n_masked - idw", "why": "identical information (fair test)"},
                      {"contrast": "arm_b - ctx_reg", "why": "AI vs conventional model with similar information"},
                      {"contrast": "ceiling recovery, every arm",
                       "definition": ("smoke-supported USG+ site-days whose eligible neighbors ALL read below 35.5: "
                                      "share each method flags (unit-weighted, missing answers count as misses), "
                                      "with the false-alarm rate on smoke-supported below-line days in the same "
                                      "stratum (bounds: missing answers counted as quiet, then as alarms), "
                                      "the units contributing, and unavailable counts"),
                       "why": ("IDW cannot flag these days by construction (120/120 missed in 2018-2020); the "
                               "question is whether AI can, and at what false-alarm cost (v11, after the ChatGPT "
                               "v10 audit)"),
                       "inference": "descriptive with denominators and unit counts; no hypothesis test"}],
    "multiplicity": ("one confirmatory test (the primary contrast, Q1). Key secondaries are reported with "
                     "unadjusted intervals labeled as such; Q2 and everything exploratory make no claims"),
    "exploratory": ["arm_a - idw", "environment effect", "identifier effect", "INTERACTION", "ctx_reg - idw",
                    "failure analysis", "compression slope", "all secondary metrics",
                    "everything in the all-regions-and-months view"],
    "equivalence_margins": [b / 100 for b in bounds],
    "equivalence_margin_basis": {
        "5": "stricter bound: about a 29% relative increase on IDW's historical site-day miss rate (17.0%, v10 rebuild)",
        "9": ("pre-declared tolerance, fixed before any AI output and not derived from data. Instrument "
              f"disagreement is context only: West July-October {rate:.4f}, smoke-supported subsets "
              f"{float(dis.iloc[8].instrument_miss_rate):.4f} (July-October) and "
              f"{float(dis.iloc[9].instrument_miss_rate):.4f} (all months), cluster-weighted "
              f"{float(dis.iloc[2].instrument_miss_rate):.4f}. No safety or measurement-noise claim")},
    "weighting": "equal weight per unit (pilot: region x date; confirmatory: adjudicated smoke-event family)",
    "bootstrap": {"draws": 2000, "seed": 2026, "resample": "units with replacement, each draw relabeled",
                  "role": "sensitivity interval and the empty-draw/zero-spread guard; not the primary interval"},
    "mode": a.mode,
    "repeats": 3,
    "generation": {"provider": a.provider, "model": a.model, "temperature": a.temperature,
                   "max_tokens": a.max_tokens, "order_seed": a.order_seed, "repeats": 3,
                   "generator_sha256": sha("09_generate.py"),
                   "tools": "none (no browsing, retrieval or code execution)",
                   "retries": ("network failures: 3 tries, then the run stops and resumes later; an answer that "
                               "does not parse is kept as a result and never retried"),
                   "returned_model_policy": "confirmatory: the run stops if the returned model differs from the snapshot",
                   "status": ("FIXED" if a.model else "NOT FIXED: engineering pilot only; choose an exact dated "
                              "snapshot before the confirmatory freeze")},
    "approval": {"status": approval_status, "record": "PROTOCOL_APPROVAL.md (dated, both partners)",
                 "record_sha256": sha(a.approval) if os.path.exists(a.approval) else None,
                 "note": "a hash proves a file did not change; only the dated approval record shows who agreed"},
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
if os.path.exists(a.stress):
    plan["inference"]["rare_effect_stress_sha256"] = sha(a.stress)
json.dump(plan, open("analysis_plan.json", "w"), indent=2)
em = json.load(open(a.eval_manifest))
em.update({"analysis_plan_sha256": sha("analysis_plan.json"), "comparator_predictions_sha256": sha(a.comparator),
           "scorer_sha256": sha("10_score.py"), "bootstrap_lib_sha256": sha("bootstrap_lib.py"),
           "generator_sha256": sha("09_generate.py"),
           "raw_sources_manifest_sha256": sha("raw_sources_manifest.csv"), "prompts_sha256": sha(a.prompts),
           "plan_frozen_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
json.dump(em, open(a.eval_manifest, "w"), indent=2)
print("analysis_plan.json written; the evaluation manifest freezes the key, plan, comparator predictions and raw sources.")
