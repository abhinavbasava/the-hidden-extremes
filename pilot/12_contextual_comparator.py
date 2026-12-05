"""Step 12: a secondary contextual conventional regression comparator. v7.1.

The regression receives the same eight-point wind-direction category as arm_b,
encoded as circular sine/cosine features. It remains feature-compressed:
arm_b also receives individual neighbor bearings and values, while the regression
uses IDW, maximum-neighbor and nearest-distance summaries. Its arm_b comparison
is exploratory, not a fair model-class comparison.

Everything below is fixed BEFORE any AI result exists. Nothing may change after
the team sees AI output.

Data: pre-2021 only. Validation pool 2018, 2019, 2020. Training rows use the SAME
leave-one-site-out neighbor, plume and weather code as the AI inputs
(context_lib.py); target-site readings never enter predictors.

Target exclusion: site-days that are targets of the run being scored (the
--targets file) never enter training or validation as labelled rows. (v7 let 26
of the 50 pilot site-days into the 2020 validation pool; they never trained the
final model, but they did inform variant selection. Fixed in v7.1.)

Sampling (fixed, seed 2026), three strata per year:
  usg          every USG+ site-day (>= 35.5)                       weight 1
  below_smoke  every below-line site-day under a Medium/Heavy HMS   weight 1
               plume (where false alarms happen)
  below_other  a random 2,000 of the remaining below-line days      weight N/2,000
The plume used for stratifying is computed from the same HMS files with the
same densest-polygon rule as context_lib.plume; every built row is checked
against context_lib.plume and the run stops on any disagreement. Rows need
>= 3 neighbors, the same rule as the targets.

Model: least squares on y = log(max(PM2.5, 0) + 1). Predictors:
  log(IDW + 1), log(max neighbor + 1), log(nearest neighbor km),
  plume Light / Medium / Heavy (none = reference), plume-unavailable flag,
  mean temperature F, dew point F, circular sine/cosine of the same eight-point
  wind-direction category shown to arm_b, wind-direction-missing flag,
  precipitation in, precipitation-missing flag, weather-missing flag,
  sin and cos of month, West-region flag.
  Not supplied: individual neighbor bearings or individual neighbor values.
  Arm B sees those additional features, so arm_b - ctx_reg is exploratory only.
Missing weather -> training means + flag. Missing precipitation -> 0 + flag.
Missing HMS file -> plume dummies 0 + plume-unavailable flag (never "no smoke").
Negative EPA readings are floored at 0 inside this model only.

Four pre-declared variants:
  fit:   unweighted  |  IPW (weighted least squares with the sampling weights)
  back:  median (exp(Xb) - 1)  |  Duan smearing (exp(Xb) * mean exp(residual) - 1)
SELECTION RULE (v7.1, fixed before any AI output exists): the comparator is the
variant with the lowest pooled leave-one-year-out BALANCED ERROR on smoke days:
  0.5 x (share of smoke-supported USG+ days predicted below 35.5)
+ 0.5 x (share of smoke-supported below-line days predicted at or above 35.5)
"Smoke-supported" = Medium or Heavy HMS plume, the same definition the primary
metric uses. Ties go to the lower population-weighted MAE. Equal weights on the
two errors (Youden-style), so no tuned parameter. Every variant's numbers are
reported, including the variant with the lowest MAE.
Change log: v7 selected by lowest population-weighted MAE. On 2018-2020
validation that rule picked the variant that MISSED 25% of smoke-supported USG+
days, against 17% for plain IDW: a comparator chosen for average accuracy was
the worst at the job the study tests. A comparator weaker than IDW on the primary
metric is a strawman, so the rule was changed to match the study's estimand
before any AI output, the plan freeze, or the pilot scoring. The change can only
make the comparator harder for the AI to beat, and the v7 table is kept in
comparator_validation_v7_mae_rule.csv.

Leave-one-year-out: fit on two years, predict the third. Denominators are
reported; a year with fewer than 30 smoke-supported USG+ rows is flagged as too
small to judge detection. Because these results CHOSE the variant, they are
model-selection validation, not an unbiased estimate of the chosen variant's
performance (Cawley and Talbot, 2010). 14_comparator_sensitivity.py re-checks
the choice without the pilot dates, without 2020, and with cluster weighting.

Disclosure (v8): the selected variant is the UNWEIGHTED fit. Its training sample
over-represents USG+ and smoky days on purpose, so the unweighted fit sits
higher than the population average. That is deliberate: it trades calibration
(average accuracy) for detection, which is the job the study tests.

Predictions for targets: the selected variant refit on --final-train-years
(2018 2019 for the 2020 pilot, so no pilot-year data trains it; 2018 2019 2020
for the confirmatory study).

Outputs (outdir): comparator_training.csv, comparator_validation.csv,
comparator_model.json, comparator_predictions.csv,
comparator_predictions_all_variants.csv, comparator_sources_manifest.csv

Usage: python 12_contextual_comparator.py site_days_2018_2020.csv.gz isd-history.csv cache_dir \
           pilot_inputs.csv outdir --years 2018 2019 2020 --final-train-years 2018 2019
"""
import argparse
import json
import os

import geopandas as gpd
import numpy as np
import pandas as pd

from comparator_lib import DENS, FEATURES, FEATURE_SCHEMA_VERSION, SEED, USG, VARIANTS, fit, predict, raw_features, scores
from context_lib import NAMES as CONTEXT_NAMES
from context_lib import Context, RANK, neighbors

ap = argparse.ArgumentParser()
ap.add_argument("site_days")
ap.add_argument("isd")
ap.add_argument("cache")
ap.add_argument("targets_inputs")
ap.add_argument("outdir")
ap.add_argument("--years", nargs="+", required=True)
ap.add_argument("--final-train-years", nargs="+", required=True)
ap.add_argument("--n-low", type=int, default=2000, help="below-line rows sampled per year")
a = ap.parse_args()
import comparator_lib  # noqa: E402
assert comparator_lib.NAMES == CONTEXT_NAMES, "plume names drifted between comparator_lib and context_lib"
os.makedirs(a.outdir, exist_ok=True)
assert all(int(y) <= 2020 for y in a.years + a.final_train_years), "pre-2021 data only"


def plume_all(C, sd):
    """Densest HMS plume code for every site-day (vectorised; same rule as context_lib.plume)."""
    out = []
    for date, g in sd.groupby("date"):
        hm = C._plumes(date)
        if hm is None:
            out.append(pd.Series([None] * len(g), index=g.index, dtype=object))
            continue
        pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(g.lon, g.lat), crs=4326, index=g.index)
        poly = hm.assign(rank=[RANK.get(str(v).strip().title(), 1) for v in hm["Density"]])[["rank", "geometry"]]
        j = gpd.sjoin(pts, poly, predicate="within", how="left")
        out.append(j.groupby(level=0)["rank"].max().fillna(0).astype(int).astype(object))
    return pd.concat(out)


# ---------- training rows ----------
C = Context(a.isd, a.cache)
C.log(a.site_days, "built by 01_site_days.py from https://aqs.epa.gov/aqsweb/airdata/daily_88101_<year>.zip")
sd = pd.read_csv(a.site_days)
sd["year"] = sd.date.str[:4]
sd = sd[sd.year.isin(a.years)].copy()
targets = pd.read_csv(a.targets_inputs)
excluded = set(zip(targets.site, targets.date))
is_target = pd.Series([(s, d) in excluded for s, d in zip(sd.site, sd.date)], index=sd.index)
print(f"target site-days excluded from training/validation labels: {int(is_target.sum())}")
sd["dens_strat"] = plume_all(C, sd)
parts, sampling = [], {}
for y, g in sd[~is_target].groupby("year"):
    hi, lo = g[g.pm25 >= USG], g[g.pm25 < USG]
    smoky = lo[lo.dens_strat.isin([2, 3])]
    rest = lo.drop(smoky.index)
    rs = rest.sample(n=min(a.n_low, len(rest)), random_state=SEED)
    sampling[y] = {"usg_all": len(hi), "below_smoke_all": len(smoky), "below_other_all": len(rest),
                   "below_other_sampled": len(rs), "below_other_weight": len(rest) / len(rs)}
    parts += [hi.assign(ipw=1.0, stratum="usg"), smoky.assign(ipw=1.0, stratum="below_smoke"),
              rs.assign(ipw=len(rest) / len(rs), stratum="below_other")]
sample = pd.concat(parts).sort_values(["date", "site"])
by_date = {k: g for k, g in sd[sd.date.isin(sample.date.unique())].groupby("date")}  # neighbors: all sites
rows, mismatch = [], 0
for i, r in enumerate(sample.itertuples()):
    nbs, idw = neighbors(by_date[r.date], r.site, r.lat, r.lon)
    if len(nbs) < 3:
        continue
    dens = C.plume(r.date, r.lat, r.lon)
    mismatch += not ((dens is None and pd.isna(r.dens_strat)) or dens == r.dens_strat)
    wx = C.weather(r.date, r.lat, r.lon)
    rows.append({"site": r.site, "date": r.date, "year": r.year, "region": r.region, "truth": r.pm25,
                 "idw": idw, "ipw": r.ipw, "stratum": r.stratum, "dens": dens,
                 **raw_features(nbs, idw, dens, wx, r.date, r.region)})
    if i % 4000 == 0:
        print(f"{i}/{len(sample)} training rows built", flush=True)
assert mismatch == 0, f"stratifying plume disagreed with context_lib.plume on {mismatch} rows"
tr = pd.DataFrame(rows)
tr["smoke_usg"] = (tr.truth >= USG) & (tr.dens >= 2)
tr["smoke_below"] = (tr.truth < USG) & (tr.dens >= 2)
tr.to_csv(os.path.join(a.outdir, "comparator_training.csv"), index=False)
print(f"training rows: {len(tr)} | by year: {tr.groupby('year').size().to_dict()} | USG+: "
      f"{tr[tr.truth >= USG].groupby('year').size().to_dict()} | smoke-supported USG+: "
      f"{tr[tr.smoke_usg].groupby('year').size().to_dict()} | weather missing: {int(tr.weather_missing.sum())}")


# ---------- leave-one-year-out validation ----------
val, pooled = [], {v: [] for v in VARIANTS + [("idw", "idw")]}
for ty in a.years:
    train, test = tr[tr.year != ty], tr[tr.year == ty]
    models = {wt: fit(train, wt) for wt in ("unweighted", "ipw")}
    for wt, back in VARIANTS:
        p = predict(models[wt], test, back)
        val.append({"test_year": ty, "method": f"ctx_{wt}_{back}", **scores(test, p)})
        pooled[(wt, back)].append(test.assign(pred=p))
    val.append({"test_year": ty, "method": "idw", **scores(test, test.idw.values)})
    pooled[("idw", "idw")].append(test.assign(pred=test.idw.values))
val = pd.DataFrame(val)
for (wt, back), lst in pooled.items():
    d = pd.concat(lst)
    name = "idw" if wt == "idw" else f"ctx_{wt}_{back}"
    val = pd.concat([val, pd.DataFrame([{"test_year": "pooled", "method": name, **scores(d, d.pred.values)}])])
val.to_csv(os.path.join(a.outdir, "comparator_validation.csv"), index=False)
show = ["test_year", "method", "n_smoke_usg", "miss_usg_smoke", "n_smoke_below", "false_alarm_smoke",
        "balanced_error", "mae_population_ipw", "mean_signed_error_usg", "smoke_too_few"]
print("\nLeave-one-year-out validation (pre-2021 only):")
print(val[show].round(3).to_string(index=False))

pv = val[(val.test_year == "pooled") & (val.method != "idw")].set_index("method")
chosen = pv.sort_values(["balanced_error", "mae_population_ipw"]).index[0]
mae_best = pv.mae_population_ipw.idxmin()
wt_c, back_c = chosen.split("_")[1], chosen.split("_")[2]
print(f"\nSELECTED (lowest pooled balanced error on smoke days): {chosen}"
      f"\nLowest population MAE (reported, not selected): {mae_best}")

# ---------- final models and target predictions ----------
final = tr[tr.year.isin(a.final_train_years)]
models = {wt: fit(final, wt) for wt in ("unweighted", "ipw")}
inp = pd.read_csv(a.targets_inputs)
feats = []
for r in inp.itertuples():
    ctx = json.loads(r.context_json)
    nbs = ctx["neighbors"]
    dk, v = np.array([n["km"] for n in nbs]), np.array([n["pm25"] for n in nbs])
    idw = float(np.sum(v / dk ** 2) / np.sum(1 / dk ** 2))
    dens = DENS.get(ctx["hms_plume"])  # "unavailable" -> None -> plume_unavailable flag
    feats.append({"target_id": r.target_id, **raw_features(nbs, idw, dens, ctx["weather"], r.date, r.region)})
fdf = pd.DataFrame(feats)
allv = fdf[["target_id"]].copy()
for wt, back in VARIANTS:
    allv[f"ctx_{wt}_{back}"] = predict(models[wt], fdf, back).round(3)
allv.to_csv(os.path.join(a.outdir, "comparator_predictions_all_variants.csv"), index=False)
allv[["target_id"]].assign(ctx_reg=allv[chosen]).to_csv(os.path.join(a.outdir, "comparator_predictions.csv"), index=False)
from protocol_lib import config_sha  # noqa: E402  (v12: stamp the design rule the comparator was built under)

json.dump({"selected_variant": chosen, "lowest_mae_variant": mae_best,
           "feature_schema_version": FEATURE_SCHEMA_VERSION,
           "design_config_sha256": config_sha(),
           "selection_rule": ("lowest pooled leave-one-year-out balanced error on smoke-supported days "
                              "(0.5 miss rate + 0.5 false-alarm rate, Medium/Heavy HMS); ties -> lower population MAE"),
           "excluded_target_site_days": int(is_target.sum()),
           "final_train_years": a.final_train_years, "validation_years": a.years,
           "model": models[wt_c], "back_transform": back_c, "features": ["intercept"] + FEATURES,
           "sampling": sampling, "n_train_final": len(final), "seed": SEED},
          open(os.path.join(a.outdir, "comparator_model.json"), "w"), indent=2)
C.manifest().to_csv(os.path.join(a.outdir, "comparator_sources_manifest.csv"), index=False)
print(f"Predictions for {len(fdf)} targets written (truth not used); {len(C.sources)} training sources hashed.")
