"""Step 22 (v17, made strict in v18): the theme's "one AI-generated dataset", one row per target site-day.

generations.csv keeps every AI answer (target x condition x repeat) and stays the raw record. This script
writes ai_generated_dataset.csv with ONE row per distinct target site-day: for each of the five information
conditions, the OFFICIAL estimate the analysis uses (aggregate_lib.repeat_estimate: median of the valid
repeats when at least two of three parse, otherwise unavailable), the number of valid repeats, the range
of the valid repeats, and the prompt hash. It adds no EPA truth, IDW or regression value.

v18 (ChatGPT v17 audit): the export must reproduce the scorer exactly and must come from one complete,
validated run. It REFUSES unless all of these hold:
  - the run manifest (<generations>.manifest.json) exists and gives the repeat count;
  - the generations grid equals prompts.jsonl targets x the five conditions x every repeat, no duplicates;
  - one provider, one requested model, one temperature, all equal to the manifest; one returned model,
    equal to the requested model;
  - every prompt hash equals prompts.jsonl; every parse flag and value agrees with the shared parser;
  - each target_id is one physical (site, date) and no (site, date) appears under two target_ids;
  - no mock rows (unless --allow-mock, fixtures only);
  - the validator postflight passes (validate_v5.validate on --pilot-dir), unless --allow-mock.

Usage: python 22_ai_dataset_summary.py generations.csv prompts.jsonl ai_generated_dataset.csv \
           --pilot-dir . [--repeats 3] [--min-rows 500] [--allow-mock]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aggregate_lib import MIN_VALID_REPEATS, repeat_estimate, reparse  # noqa: E402

CONDITIONS = ["arm_a", "arm_n", "arm_n_masked", "arm_b", "arm_b_masked"]
ID_COLS = ["target_id", "site", "site_name", "state", "region", "lat", "lon", "date"]


def _truthy(s):
    return s.astype(str).str.lower().isin(["true", "1"])


def integrity_problems(g, prm, man, allow_mock=False):
    """Every reason this run cannot be the competition export (empty list = complete and consistent)."""
    p = []
    reps = int(man.get("repeats", 0))
    if reps < MIN_VALID_REPEATS:
        p.append(f"run manifest gives {reps} repeats; at least {MIN_VALID_REPEATS} are needed")
    conds = set(prm.generation_condition)
    if conds != set(CONDITIONS):
        p.append(f"prompts cover conditions {sorted(conds)}; all five are required: {CONDITIONS}")
    per_target = prm.groupby("target_id").generation_condition.nunique()
    if (per_target != len(CONDITIONS)).any():
        p.append(f"{int((per_target != len(CONDITIONS)).sum())} target(s) lack one or more of the five conditions")
    key = ["target_id", "generation_condition", "repeat"]
    got = list(g[key].itertuples(index=False, name=None))
    expected = {(t, c, r) for t, c in zip(prm.target_id, prm.generation_condition) for r in range(1, reps + 1)}
    if len(got) != len(set(got)):
        p.append("duplicate target x condition x repeat rows")
    if set(got) != expected:
        p.append(f"grid mismatch with prompts x repeats: {len(expected - set(got))} missing, "
                 f"{len(set(got) - expected)} unexpected")
    for col, mk in [("provider", "provider"), ("requested_model", "model"), ("temperature", "temperature")]:
        if col in g and (g[col].nunique() != 1 or (mk in man and g[col].iloc[0] != man[mk])):
            p.append(f"{col} varies across rows or differs from the run manifest")
    if g.returned_model.nunique() != 1:
        p.append(f"more than one returned model: {sorted(map(str, g.returned_model.unique()))}")
    elif str(g.returned_model.iloc[0]) != str(g.requested_model.iloc[0]):
        p.append("returned model differs from the requested model")
    h = g.merge(prm[["target_id", "generation_condition", "prompt_sha256"]],
                on=["target_id", "generation_condition"], how="left", suffixes=("", "_expected"))
    if (h.prompt_sha256 != h.prompt_sha256_expected).any():
        p.append("prompt hashes do not match prompts.jsonl")
    rp = g.raw_response.map(reparse) if "raw_response" in g else pd.Series([None] * len(g))
    ok = _truthy(g.parse_ok)
    val = pd.to_numeric(g.ai_pm25_ug_m3, errors="coerce")
    if (rp.notna() != ok).any() or (ok & ~np.isclose(rp.fillna(-1).astype(float), val.fillna(-1))).any():
        p.append("parse flags or values disagree with the shared parser")
    ids = g.drop_duplicates(["target_id", "site", "date"])
    if ids.target_id.duplicated().any():
        p.append("a target_id maps to more than one (site, date)")
    if ids.duplicated(["site", "date"]).any():
        p.append("one physical (site, date) appears under more than one target_id")
    if _truthy(g.is_mock).any() and not allow_mock:
        p.append("mock rows present")
    return p


def summarize(g):
    """One row per target: official estimate (shared rule), valid-repeat count and range, prompt hash."""
    g = g.copy()
    g["_v"] = g.raw_response.map(reparse) if "raw_response" in g else np.where(
        _truthy(g.parse_ok), pd.to_numeric(g.ai_pm25_ug_m3, errors="coerce"), np.nan)
    out = g.drop_duplicates("target_id").set_index("target_id")[[c for c in ID_COLS if c != "target_id"]].copy()
    for c in CONDITIONS:
        sub = g[g.generation_condition == c].groupby("target_id")
        vals = sub["_v"].agg(lambda s: [x for x in s if x is not None and np.isfinite(x)])
        out[f"{c}_estimate_ug_m3"] = vals.map(repeat_estimate)
        out[f"{c}_n_valid_repeats"] = vals.map(len).reindex(out.index).fillna(0).astype(int)
        out[f"{c}_valid_repeat_min_ug_m3"] = vals.map(lambda v: min(v) if v else np.nan)
        out[f"{c}_valid_repeat_max_ug_m3"] = vals.map(lambda v: max(v) if v else np.nan)
        out[f"{c}_prompt_sha256"] = sub.prompt_sha256.agg(lambda s: ";".join(sorted(set(map(str, s)))))
    out["returned_model"] = ";".join(sorted(set(map(str, g.returned_model.dropna()))))
    out["estimate_rule"] = f"median of valid repeats when >= {MIN_VALID_REPEATS} parse; otherwise unavailable"
    return out.reset_index()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("generations")
    ap.add_argument("prompts")
    ap.add_argument("out")
    ap.add_argument("--pilot-dir", default=None, help="folder for the validator postflight (required unless --allow-mock)")
    ap.add_argument("--min-rows", type=int, default=500)
    ap.add_argument("--allow-mock", action="store_true", help="fixture runs only")
    a = ap.parse_args()
    mpath = a.generations + ".manifest.json"
    if not os.path.exists(mpath):
        sys.exit(f"REFUSED: no run manifest at {mpath}")
    man = json.load(open(mpath))
    g = pd.read_csv(a.generations)
    prm = pd.DataFrame([json.loads(x) for x in open(a.prompts)])
    probs = integrity_problems(g, prm, man, a.allow_mock)
    if probs:
        sys.exit("REFUSED: " + "; ".join(probs))
    if not a.allow_mock:
        if not a.pilot_dir:
            sys.exit("REFUSED: --pilot-dir is required so the validator postflight can run")
        # the validator's own command line, as the pipeline runs it (it sets the target count and years)
        import subprocess
        years = sorted({str(d)[:4] for d in g.date})
        cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "validate_v5.py"),
               a.pilot_dir, "--run", os.path.abspath(a.generations), "--repeats", str(int(man["repeats"])),
               "--n-targets", str(prm.target_id.nunique()), "--years", *years]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or "POSTFLIGHT PASS" not in r.stdout:
            sys.exit("REFUSED: validator postflight failed: " + (r.stdout + r.stderr).strip().splitlines()[-1][:300]
                     if (r.stdout + r.stderr).strip() else "REFUSED: validator postflight failed")
    out = summarize(g)
    out.to_csv(a.out, index=False)
    avail = sum(out[f"{c}_estimate_ug_m3"].notna().sum() for c in CONDITIONS)
    print(f"{len(out)} distinct target site-days x 5 conditions; {avail} available official estimates; "
          f"{len(g)} raw AI answers kept in {a.generations} -> {a.out}")
    if len(out) < a.min_rows:
        print(f"WARNING: fewer than {a.min_rows} distinct target site-days. TSA requires a data source with at "
              f"least 500 rows; repeats of one target are not separate observations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
