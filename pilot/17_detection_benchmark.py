"""Step 17: secondary detection benchmark, a class-balanced logistic classifier. PROPOSED v12,
fixed BEFORE any AI output.

Why (ChatGPT v11 audit): a class-balanced logistic regression on the comparator's
own features recovered 21 of 119 historical hidden highs (2018-2020, West,
smoke-supported), so "IDW missed 120 of 120" does not generalize to every
conventional method. A judge will ask why an expensive language model beats a
cheap classifier. This script turns that exploratory finding into a frozen,
secondary benchmark the AI must also face.

Disclosures (read them out if asked):
  - post hoc origin: proposed after an exploratory run showed it beating IDW on
    balanced error. The settings below are fixed now, before any AI output, and
    are never tuned again; its validation numbers are model-selection evidence,
    not an independent test (Cawley and Talbot 2010).
  - classification only: it says whether a day reaches 35.5, not a concentration,
    so it enters the recovery matrix and the ceiling table, never the primary
    contrast or any error metric.
  - training population decides the ranking (v13 wording, corrected after the ChatGPT
    v12 audit): trained on West smoke-supported rows, the logistic beats the
    regression trained on the same rows (balanced error 9.67% vs 10.21%); trained
    on every comparator row, the regression wins (10.14% vs 10.32%). Both blocks
    are reported. It recovers 21 of 119 hidden highs either way. (Claude's v12
    text said the edge vanishes on matched rows; that was wrong.)
  - precision: on hidden (ceiling) days a flag is right far more often than the
    base rate, but most hidden-day flags are still false alarms; both numbers are
    printed.

Fixed settings: features = comparator_lib.FEATURES (the comparator's own); missing
values -> training means; standardized; L2 logistic regression, C = 1.0,
class_weight = "balanced", lbfgs, max_iter 1000, random_state 2026; flag when the
predicted probability >= 0.5. Validation: leave one year out over 2018-2020.
Final model: all of 2018-2020 West smoke-supported rows, never a confirmatory year.

Usage: python 17_detection_benchmark.py comparator_training.csv pilot_inputs.csv <outdir>
Outputs: detection_validation.csv, detector_predictions.csv (target_id, det_prob,
det_flag), detector_model.json
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from comparator_lib import DENS, FEATURES, USG, fit, predict, raw_features
from protocol_lib import config_sha

ap = argparse.ArgumentParser()
ap.add_argument("training")
ap.add_argument("targets_inputs")
ap.add_argument("outdir")
a = ap.parse_args()
os.makedirs(a.outdir, exist_ok=True)
tr = pd.read_csv(a.training)
tr["year"] = tr.year.astype(str)
SETTINGS = {"C": 1.0, "class_weight": "balanced", "solver": "lbfgs", "max_iter": 1000, "random_state": 2026}


def logit():
    return make_pipeline(SimpleImputer(strategy="mean", keep_empty_features=True), StandardScaler(),
                         LogisticRegression(**SETTINGS))


def west_smoke(d):
    return d[(d.region == "West") & (d.smoke_usg | d.smoke_below)]


rows = []
for train_pop in ("West smoke-supported", "all comparator rows"):
    pieces = []
    for y in sorted(tr.year.unique()):
        train, test = tr[tr.year != y], west_smoke(tr[tr.year == y]).copy()
        if train_pop == "West smoke-supported":
            train = west_smoke(train)
        lr = logit().fit(train[FEATURES], train.truth >= USG)
        test["logistic"] = lr.predict_proba(test[FEATURES])[:, 1] >= 0.5
        test["regression_unweighted_smearing"] = predict(fit(train, "unweighted"), test, "smearing") >= USG
        test["idw_flag"] = test.idw >= USG
        test["max_neighbor_flag"] = np.expm1(test.log_max_nb) >= USG - 1e-9
        pieces.append(test)
    d = pd.concat(pieces)
    hi, ce = d.truth >= USG, np.expm1(d.log_max_nb) < USG - 1e-9
    for m in ("logistic", "regression_unweighted_smearing", "idw_flag", "max_neighbor_flag"):
        if train_pop != "West smoke-supported" and m in ("idw_flag", "max_neighbor_flag"):
            continue  # no training: identical in both blocks
        f = d[m].astype(bool)
        hr, hf = int((hi & ce & f).sum()), int((~hi & ce & f).sum())
        rows.append({"training_population": train_pop if m not in ("idw_flag", "max_neighbor_flag") else "none",
                     "method": m, "test_rows": len(d), "high": int(hi.sum()), "low": int((~hi).sum()),
                     "miss": int((hi & ~f).sum()), "false_alarm": int((~hi & f).sum()),
                     "balanced_error": float(((~f[hi]).mean() + f[~hi].mean()) / 2),
                     "hidden_high": int((hi & ce).sum()), "hidden_low": int((~hi & ce).sum()),
                     "hidden_recovered": hr, "hidden_false_alarm": hf,
                     "hidden_precision": hr / (hr + hf) if hr + hf else np.nan,
                     "hidden_base_rate": float((hi & ce).sum() / ce.sum())})
val = pd.DataFrame(rows)
val.to_csv(os.path.join(a.outdir, "detection_validation.csv"), index=False)
pd.set_option("display.width", 250)
print("Leave-one-year-out, 2018-2020 West smoke-supported test rows (model-selection evidence):")
print(val.round(4).to_string(index=False))

# ---------- frozen final model and target predictions ----------
final = west_smoke(tr)
lr = logit().fit(final[FEATURES], final.truth >= USG)
inp = pd.read_csv(a.targets_inputs)
feats = []
for r in inp.itertuples():
    ctx = json.loads(r.context_json)
    nbs = ctx["neighbors"]
    dk, v = np.array([n["km"] for n in nbs]), np.array([n["pm25"] for n in nbs])
    idw = float(np.sum(v / dk ** 2) / np.sum(1 / dk ** 2))
    feats.append({"target_id": r.target_id,
                  **raw_features(nbs, idw, DENS.get(ctx["hms_plume"]), ctx["weather"], r.date, r.region)})
fdf = pd.DataFrame(feats)
prob = lr.predict_proba(fdf[FEATURES])[:, 1]
pd.DataFrame({"target_id": fdf.target_id, "det_prob": prob.round(6), "det_flag": prob >= 0.5}).to_csv(
    os.path.join(a.outdir, "detector_predictions.csv"), index=False)
imp, sc, clf = lr.named_steps.values()
json.dump({"status": "PROPOSED secondary detection benchmark (v12); the team approves or drops it before any AI output",
           "settings": SETTINGS, "features": FEATURES, "threshold": 0.5,
           "training": "2018-2020 West rows under a Medium or Heavy HMS plume (comparator_training.csv)",
           "n_train": len(final), "n_train_high": int((final.truth >= USG).sum()),
           "impute_means": imp.statistics_.tolist(), "scale_mean": sc.mean_.tolist(), "scale_sd": sc.scale_.tolist(),
           "coef": clf.coef_[0].tolist(), "intercept": float(clf.intercept_[0]),
           "design_config_sha256": config_sha()},
          open(os.path.join(a.outdir, "detector_model.json"), "w"), indent=2)
print(f"\nFrozen detector: {len(final)} training rows; {int(prob.__ge__(0.5).sum())} of {len(fdf)} targets flagged "
      f"(truth not used). PROPOSED: enters the scorer's recovery matrix and ceiling table only.")
sys.exit(0)
