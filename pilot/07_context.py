"""Step 7 (pilot): build the model inputs, the neighbor baseline, a separate scoring
key and a frozen evaluation manifest.

Design: leave-one-site-out. Each target is reconstructed as if ITS monitor alone
were missing that day; every other monitor keeps its real reading. Two targets
can therefore appear in each other's neighbor lists (e.g. P042 and P046), which
is correct for this design. All rules live in context_lib.py, shared with the
conventional comparator (12_contextual_comparator.py).

Outputs (the split keeps answers out of the generation workspace):
  pilot_inputs.csv          everything the prompts may use. NO truth, NO stratum.
  scoring_key.csv           truth, stratum, cluster, IDW. Only the scorer reads it.
  evaluation_manifest.json  SHA-256 of the scoring key and inputs, written now,
                            BEFORE any generation; the scorer refuses a key that
                            no longer matches it.
  sources_manifest.csv      URL and SHA-256 of every source file used.

Confirmatory bridge (v12, ChatGPT v11 audit): the targets file may instead be
the sampler's output (episodes/07_sample_confirmatory.py). Then family_id,
episode_id, adjudicated_wildfire, the strata and the design weights go into
the scoring key ONLY (never the inputs), every target needs the configured
neighbor minimum, and each target's neighbor maximum and IDW are recomputed
and must equal the registry's values, so the AI, IDW and the sampler see the
same neighbors. The manifest records the sample and design-config hashes.

Usage: python 07_context.py pilot_targets.csv site_days_2020.csv.gz isd-history.csv cache_dir outdir [raw EPA files to hash ...]
"""
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd

from context_lib import MIN_NEIGHBORS, NAMES, Context, MIN_KM, neighbors, sha
from protocol_lib import config_sha

CONFIRM_COLS = ["family_id", "episode_id", "adjudicated_wildfire", "design_weight", "N_cell", "n_cell",
                "inclusion_probability", "high", "ceiling"]
OPTIONAL_COLS = ["cell_idw_miss_rate"]  # v14: exact frame IDW miss rate per cell, for the known-frame estimator

targets_path, sd_path, isd_path, cache, outdir = sys.argv[1:6]
raw_epa = sys.argv[6:]
os.makedirs(outdir, exist_ok=True)
C = Context(isd_path, cache)
C.log(sd_path, "built by 01_site_days.py from the EPA AQS daily_88101_<year>.zip archives")
for f in raw_epa:
    name = os.path.basename(f)
    C.log(f, f"https://aqs.epa.gov/aqsweb/airdata/{name}" if name.endswith(".zip")
          else f"extracted from {name.rsplit('.', 1)[0]}.zip")

t = pd.read_csv(targets_path)
CONFIRM = "family_id" in t.columns
if CONFIRM:
    miss = [c for c in CONFIRM_COLS + ["truth_pm25", "max_neighbor", "idw"] if c not in t.columns]
    if miss:
        sys.exit(f"REFUSED: the confirmatory sample lacks {miss}")
    if t.target_id.duplicated().any() or t.duplicated(["site", "date"]).any():
        sys.exit("REFUSED: duplicate target IDs or site-dates in the sample")
    if not t.adjudicated_wildfire.astype(str).str.lower().eq("true").all():
        sys.exit("REFUSED: the sample includes rows that are not adjudicated (a SIZING sample cannot build "
                 "confirmatory inputs)")
    w = pd.to_numeric(t.design_weight, errors="coerce")
    if not (np.isfinite(w).all() and (w >= 1).all()):
        sys.exit("REFUSED: every design weight must be finite and at least 1 (N/n)")
sd = pd.read_csv(sd_path)
sd = sd[sd.date.isin(t.date.unique())]
by_date = {k: g for k, g in sd.groupby("date")}
inputs, key = [], []
for r in t.itertuples():
    nbs, idw = neighbors(by_date[r.date], r.site, r.lat, r.lon)
    assert nbs and all(n["km"] >= MIN_KM for n in nbs) and r.site not in {n["site_id"] for n in nbs}
    if len(nbs) < MIN_NEIGHBORS:
        sys.exit(f"REFUSED: {r.target_id} has {len(nbs)} neighbors; the design needs {MIN_NEIGHBORS}")
    if CONFIRM and (abs(max(n["pm25"] for n in nbs) - r.max_neighbor) > 1e-6 or abs(idw - r.idw) > 1e-6):
        sys.exit(f"REFUSED: {r.target_id} neighbors differ from the registry (radius or data changed since sampling)")
    dens = C.plume(r.date, r.lat, r.lon)
    wx = C.weather(r.date, r.lat, r.lon)
    ctx = {"neighbors": nbs, "hms_plume": NAMES[dens] if dens is not None else "unavailable", "weather": wx}
    inputs.append({"target_id": r.target_id, "site": r.site, "site_name": r.site_name, "state": r.state,
                   "region": r.region, "lat": r.lat, "lon": r.lon, "date": r.date,
                   "context_json": json.dumps(ctx)})
    extra = ({c: getattr(r, c) for c in CONFIRM_COLS + [c for c in OPTIONAL_COLS if c in t.columns]}
             if CONFIRM else {"cluster": r.cluster})
    stratum = (f"{'high' if r.high else 'low'}_{'ceiling' if r.ceiling else 'open'}" if CONFIRM else r.stratum)
    key.append({"target_id": r.target_id, "stratum": stratum, **extra,
                "truth_pm25": r.truth_pm25, "baseline_idw": round(idw, 3),
                "n_neighbors": len(nbs), "nearest_neighbor_km": float(min(n["km"] for n in nbs)),
                "hms_plume": ctx["hms_plume"], "weather_missing": wx is None})

ip, kp = os.path.join(outdir, "pilot_inputs.csv"), os.path.join(outdir, "scoring_key.csv")
pd.DataFrame(inputs).to_csv(ip, index=False)
k = pd.DataFrame(key)
k.to_csv(kp, index=False)
POPULATION = (str(t.population.iloc[0]) if CONFIRM and "population" in t else "primary")
if CONFIRM and "population" in t and t.population.nunique() != 1:
    sys.exit("REFUSED: the sample mixes populations; build each separately")
json.dump({"scoring_key_sha256": sha(kp), "inputs_sha256": sha(ip), "n_targets": len(k), "population": POPULATION,
           "design_config_sha256": config_sha(), "kind": "confirmatory" if CONFIRM else "engineering_pilot",
           "targets_sha256": sha(targets_path),
           "frozen_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "note": "Written before any AI generation. The scorer refuses a scoring key that differs."},
          open(os.path.join(outdir, "evaluation_manifest.json"), "w"), indent=2)
C.manifest().to_csv(os.path.join(outdir, "sources_manifest.csv"), index=False)
print(len(k), "targets |", "plume:", k.hms_plume.value_counts().to_dict(),
      "| weather missing:", int(k.weather_missing.sum()), "| neighbors:", k.n_neighbors.value_counts().to_dict())
print(len(C.sources), "source files hashed")
