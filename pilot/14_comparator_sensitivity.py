"""Step 14: comparator integrity and sensitivity checks (v8). No AI output involved.

The leave-one-year-out numbers from 12_contextual_comparator.py chose the
comparator, so they are MODEL-SELECTION validation, not an unbiased test of the
chosen variant (Cawley and Talbot, 2010, JMLR 11:2079-2107). This script asks
whether that choice is fragile. It reads only comparator_training.csv and the
frozen outputs; it builds nothing new and changes nothing frozen.

Part A, reproduction: refit both weightings on --final-train-years rows with
comparator_lib (the same code 12 used) and rebuild every target prediction.
Stops if any value differs from comparator_predictions_all_variants.csv.

Part B, sensitivity of the selection rule (lowest pooled balanced error on
smoke-supported days), each scenario reported for all four variants and IDW:
  frozen              as run: validation years 2018-2020, site-day weighting
  no_pilot_dates      every row on any of the 28 pilot dates removed
                      (v7 removed only the 50 pilot site-days)
  years_2018_2019     validation on 2018 and 2019 only (no 2020 at all)
  cluster_weighted    each region x date cluster counts equally, matching
                      how the confirmatory analysis weights smoke episodes
  no_pilot_cluster    the two above combined
Output: comparator_sensitivity.csv. If every scenario picks the frozen variant,
the choice does not hinge on the pilot year or on the weighting scheme.

Usage: python 14_comparator_sensitivity.py comparator_training.csv pilot_inputs.csv
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own folder (works under python -I)
from comparator_lib import DENS, FEATURES, FEATURE_SCHEMA_VERSION, USG, VARIANTS, fit, predict, raw_features  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("training")
ap.add_argument("targets_inputs")
ap.add_argument("--model", default="comparator_model.json")
ap.add_argument("--frozen", default="comparator_predictions_all_variants.csv")
ap.add_argument("--out", default="comparator_sensitivity.csv")
a = ap.parse_args()

tr = pd.read_csv(a.training, dtype={"year": str})
missing_features = sorted(set(FEATURES) - set(tr.columns))
if missing_features:
    sys.exit("REFUSED: comparator_training.csv predates the current comparator feature schema; "
             f"missing {missing_features}. Rebuild comparator training, model and predictions with "
             "12_contextual_comparator.py before running sensitivity.")
tr["smoke_usg"] = tr.smoke_usg.astype(bool)
tr["smoke_below"] = tr.smoke_below.astype(bool)
tr["cluster"] = tr.region + "|" + tr.date
model = json.load(open(a.model))
if model.get("feature_schema_version") != FEATURE_SCHEMA_VERSION:
    sys.exit("REFUSED: comparator_model.json predates the current feature schema; rebuild the comparator with "
             "12_contextual_comparator.py before running sensitivity.")
inp = pd.read_csv(a.targets_inputs)

# ---------- Part A: reproduce the frozen predictions ----------
final = tr[tr.year.isin(model["final_train_years"])]
models = {wt: fit(final, wt) for wt in ("unweighted", "ipw")}
feats = []
for r in inp.itertuples():
    ctx = json.loads(r.context_json)
    nbs = ctx["neighbors"]
    dk, v = np.array([n["km"] for n in nbs]), np.array([n["pm25"] for n in nbs])
    idw = float(np.sum(v / dk ** 2) / np.sum(1 / dk ** 2))
    feats.append({"target_id": r.target_id,
                  **raw_features(nbs, idw, DENS.get(ctx["hms_plume"]), ctx["weather"], r.date, r.region)})
fdf = pd.DataFrame(feats)
frozen = pd.read_csv(a.frozen).set_index("target_id").loc[fdf.target_id]
worst = 0.0
for wt, back in VARIANTS:
    col = f"ctx_{wt}_{back}"
    worst = max(worst, float(np.max(np.abs(predict(models[wt], fdf, back).round(3) - frozen[col].values))))
if worst > 0.0011:
    sys.exit(f"STOP: refit predictions differ from the frozen file by up to {worst:.4f} ug/m3")
print(f"Part A: all 4 x {len(fdf)} frozen predictions reproduce from comparator_training.csv "
      f"(max difference {worst:.4f} ug/m3)\n")


# ---------- Part B: selection sensitivity ----------
def loyo(d, years):
    out = []
    for ty in years:
        train, test = d[(d.year != ty) & d.year.isin(years)], d[d.year == ty]
        fits = {wt: fit(train, wt) for wt in ("unweighted", "ipw")}
        for wt, back in VARIANTS:
            out.append(test.assign(method=f"ctx_{wt}_{back}", pred=predict(fits[wt], test, back)))
        out.append(test.assign(method="idw", pred=test.idw.values))
    return pd.concat(out)


def balanced(g, cluster_weighted):
    su, sb = g[g.smoke_usg], g[g.smoke_below]
    miss, fa = (su.pred < USG).astype(float), (sb.pred >= USG).astype(float)
    if cluster_weighted:
        m = miss.groupby(su.cluster).mean().mean()
        f = (fa * sb.ipw).groupby(sb.cluster).sum().div(sb.ipw.groupby(sb.cluster).sum()).mean()
        n_su, n_sb = su.cluster.nunique(), sb.cluster.nunique()
    else:
        m, f = miss.mean(), np.average(fa, weights=sb.ipw)
        n_su, n_sb = len(su), len(sb)
    return {"miss_usg_smoke": m, "false_alarm_smoke": f, "balanced_error": (m + f) / 2,
            "n_smoke_usg": n_su, "n_smoke_below": n_sb}


pilot_dates = set(inp.date)
years = sorted(tr.year.unique())
scen = {"frozen": (tr, years, False),
        "no_pilot_dates": (tr[~tr.date.isin(pilot_dates)], years, False),
        "years_2018_2019": (tr, ["2018", "2019"], False),
        "cluster_weighted": (tr, years, True),
        "no_pilot_cluster": (tr[~tr.date.isin(pilot_dates)], years, True)}
rows = []
for name, (d, yrs, cw) in scen.items():
    p = loyo(d, yrs)
    for meth, g in p.groupby("method"):
        rows.append({"scenario": name, "weighting": "cluster" if cw else "site-day", "method": meth, **balanced(g, cw)})
res = pd.DataFrame(rows)
res["selected"] = False
for name, g in res[res.method != "idw"].groupby("scenario"):
    res.loc[g.sort_values("balanced_error").index[0], "selected"] = True
res.round(4).to_csv(a.out, index=False)
summary = []
for name, g in res.groupby("scenario", sort=False):
    sel = g[g.selected].iloc[0]
    idw = g[g.method == "idw"].iloc[0]
    summary.append({"scenario": name, "selected": sel.method, "selected_balanced": round(sel.balanced_error, 4),
                    "idw_balanced": round(idw.balanced_error, 4), "selected_miss": round(sel.miss_usg_smoke, 4),
                    "selected_false_alarm": round(sel.false_alarm_smoke, 4), "n_smoke_usg": int(sel.n_smoke_usg)})
summary = pd.DataFrame(summary)
print("Part B: does the selection rule pick the same variant under each restriction?")
print(summary.to_string(index=False))
same = (summary.selected == model["selected_variant"]).all()
print(f"\nFrozen variant {model['selected_variant']} selected in every scenario: {same}")
print(f"Wrote {a.out}. These remain historical model-selection checks, not an independent test.")
