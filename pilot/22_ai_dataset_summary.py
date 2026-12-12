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

v18.1 (consolidated Dec 7 audit): the repeat count, model and settings are checked against the FROZEN PLAN
(aggregate_lib.frozen_run_problems, shared with the scorer), not the run's own manifest; site metadata is
rebuilt from the trusted pilot_inputs.csv and must match the rows exactly; and the export has three modes,
stamped on every row in dataset_status:
  (default) competition   approved confirmatory plan + approval record hash + live transport only
  --engineering           engineering-pilot rows, stamped ENGINEERING_PILOT_NOT_FOR_SUBMISSION
  --fixture/--allow-mock  synthetic or mock rows, stamped SYNTHETIC_FIXTURE_NOT_FOR_SUBMISSION
Rows from a synthetic or patched transport, fixture request IDs, mock rows or rows without transport
provenance can never pass the competition mode. Competition mode also hard-fails below 500 distinct
target site-days and cannot lower that floor; smaller engineering and fixture exports are allowed but
are stamped NOT_FOR_SUBMISSION. Repeated responses and experimental conditions do not add site-days.

Usage: python 22_ai_dataset_summary.py generations.csv prompts.jsonl ai_generated_dataset.csv \
           --pilot-dir . [--engineering | --fixture] [--approval ../PROTOCOL_APPROVAL.md] [--min-rows 500]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aggregate_lib import (MIN_VALID_REPEATS, frozen_run_problems, provenance_problems,  # noqa: E402
                           repeat_estimate, reparse)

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
    for col, mk in [("provider", "provider"), ("requested_model", "model"), ("temperature", "temperature"),
                      ("max_tokens", "max_tokens"), ("effort", "effort"), ("thinking", "thinking"),
                      ("api_version", "api_version"), ("max_attempts", "max_attempts"),
                      ("model_training_cutoff", "model_training_cutoff"),
                      ("retry_policy_version", "retry_policy_version"), ("retry_policy_sha256", "retry_policy_sha256")]:
        if col not in g or g[col].nunique() != 1 or g[col].iloc[0] != man.get(mk):
            p.append(f"{col} is missing, varies across rows or differs from the run manifest")
    if "attempts" not in g:
        p.append("actual HTTP attempts are missing from generation rows")
    else:
        attempts = pd.to_numeric(g.attempts, errors="coerce")
        if attempts.isna().any() or (attempts < 1).any() or (attempts > int(man.get("max_attempts", 0))).any():
            p.append("actual HTTP attempts fall outside the frozen max_attempts bound")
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


META = ["site", "site_name", "state", "region", "lat", "lon", "date"]


def metadata_problems(g, inputs):
    """Every generated row's site metadata must equal the trusted input table for its target_id."""
    inp = inputs.drop_duplicates("target_id").set_index("target_id")
    missing = sorted(set(g.target_id) - set(inp.index))
    if missing:
        return [f"{len(missing)} target(s) not in pilot_inputs.csv"]
    if set(inp.index) != set(g.target_id):
        return ["pilot_inputs.csv targets differ from the generated targets"]
    rows = g.drop_duplicates(["target_id"] + META).set_index("target_id")
    if rows.index.duplicated().any():
        return ["a target_id carries more than one metadata combination"]
    bad = []
    for c in META:
        a_, b_ = rows[c].reindex(inp.index), inp[c]
        if c in ("lat", "lon"):
            diff = ~np.isclose(pd.to_numeric(a_, errors="coerce"), pd.to_numeric(b_, errors="coerce"), atol=1e-9)
        else:
            diff = a_.astype(str).str.strip() != b_.astype(str).str.strip()
        if diff.any():
            bad.append(f"{c} differs from pilot_inputs.csv for {int(diff.sum())} target(s)")
    return bad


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


def competition_row_count_problem(n_rows, min_rows, status):
    """Fail closed on the competition export's conservative 500 distinct-site-day floor.

    Engineering and synthetic fixtures may be smaller; they are explicitly stamped
    NOT_FOR_SUBMISSION and remain useful for pipeline tests.
    """
    if status != "CONFIRMATORY_COMPETITION_DATASET":
        return None
    if int(min_rows) < 500:
        return "--min-rows cannot be below 500 for a confirmatory competition export"
    if int(n_rows) < int(min_rows):
        return (f"{int(n_rows)} physical target site-days; at least {int(min_rows)} are required. "
                "Repeated conditions or model responses do not count as additional site-days.")
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("generations")
    ap.add_argument("prompts")
    ap.add_argument("out")
    ap.add_argument("--pilot-dir", required=True, help="folder with pilot_inputs.csv and analysis_plan.json")
    ap.add_argument("--approval", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                                       "PROTOCOL_APPROVAL.md"))
    ap.add_argument("--min-rows", type=int, default=500)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--engineering", action="store_true", help="engineering-pilot export, never for submission")
    mode.add_argument("--fixture", "--allow-mock", dest="fixture", action="store_true",
                      help="synthetic or mock fixtures only, never for submission")
    a = ap.parse_args()
    status = ("SYNTHETIC_FIXTURE_NOT_FOR_SUBMISSION" if a.fixture else
              "ENGINEERING_PILOT_NOT_FOR_SUBMISSION" if a.engineering else "CONFIRMATORY_COMPETITION_DATASET")
    mpath = a.generations + ".manifest.json"
    if not os.path.exists(mpath):
        sys.exit(f"REFUSED: no run manifest at {mpath}")
    man = json.load(open(mpath))
    plan_path = os.path.join(a.pilot_dir, "analysis_plan.json")
    if not os.path.exists(plan_path):
        sys.exit(f"REFUSED: no frozen analysis plan at {plan_path}")
    plan = json.load(open(plan_path))
    g = pd.read_csv(a.generations)
    prm = pd.DataFrame([json.loads(x) for x in open(a.prompts)])
    inputs = pd.read_csv(os.path.join(a.pilot_dir, "pilot_inputs.csv"), dtype={"target_id": str, "site": str})
    g["target_id"] = g.target_id.astype(str)
    prm["target_id"] = prm.target_id.astype(str)
    probs = integrity_problems(g, prm, man, allow_mock=a.fixture)
    probs += frozen_run_problems(plan, man, a.approval, require_approved_confirmatory=status.startswith("CONFIRM"))
    probs += metadata_problems(g, inputs)
    if not a.fixture:
        probs += provenance_problems(g)
    if probs:
        sys.exit("REFUSED: " + "; ".join(dict.fromkeys(probs)))
    # the validator's own command line, as the pipeline runs it (it sets the target count and years)
    import subprocess
    years = sorted({str(d)[:4] for d in inputs.date})
    cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "validate_v5.py"),
           a.pilot_dir, "--run", os.path.abspath(a.generations), "--repeats", str(int(man["repeats"])),
           "--n-targets", str(prm.target_id.nunique()), "--years", *years] + (["--allow-mock"] if a.fixture else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or "POSTFLIGHT PASS" not in r.stdout:
        tail = (r.stdout + r.stderr).strip().splitlines()
        sys.exit("REFUSED: validator postflight failed: " + (tail[-1][:300] if tail else "no output"))
    # metadata comes from the trusted inputs, not from the generation rows
    g = g.drop(columns=[c for c in META if c in g]).merge(inputs[["target_id"] + META], on="target_id", how="left")
    out = summarize(g)
    out.insert(1, "dataset_status", status)
    row_problem = competition_row_count_problem(len(out), a.min_rows, status)
    if row_problem:
        sys.exit("REFUSED: " + row_problem)
    out.to_csv(a.out, index=False)
    n_cells = len(out) * len(CONDITIONS)
    avail = sum(out[f"{c}_estimate_ug_m3"].notna().sum() for c in CONDITIONS)
    print(f"[{status}] {len(out)} physical target site-days; {n_cells} target x condition cells "
          f"({avail} available official estimates); {len(g)} raw AI responses "
          f"({int(man['repeats'])} repeats per cell, kept in {a.generations}) -> {a.out}")
    if len(out) < a.min_rows:
        print(f"WARNING: engineering/fixture export has fewer than {a.min_rows} physical target site-days; "
              "it is stamped NOT_FOR_SUBMISSION. Never count repeats as separate observations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
