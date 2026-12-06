"""Step 22 (v17): the theme's "one AI-generated dataset" as one row per target site-day.

generations.csv keeps every AI answer (target x condition x repeat) and stays the raw record.
This script derives a companion file, ai_generated_dataset.csv, with ONE row per distinct target
site-day: for each of the five information conditions, the median, minimum and maximum of the
parsed repeat answers, the number of parsed answers, and the prompt hashes. It adds no EPA truth,
no IDW value and no regression value, so the file holds only what the model generated plus the
target's identity (site, date, location) that the prompt already carried.

Why: TSA's guide requires a data source with at least 500 rows, and the 2026-27 theme requires one
AI-generated dataset in a structured format. Repeats of the same target are not independent
observations, so the honest count is distinct target site-days, which this file makes explicit.

Usage: python 22_ai_dataset_summary.py generations.csv ai_generated_dataset.csv [--min-rows 500]
Refuses mixed models, mock rows in a non-mock run, and duplicate (target, condition, repeat) keys.
"""
import argparse
import sys

import numpy as np
import pandas as pd

CONDITIONS = ["arm_a", "arm_n", "arm_n_masked", "arm_b", "arm_b_masked"]
ID_COLS = ["target_id", "site", "site_name", "state", "region", "lat", "lon", "date"]


def summarize(g):
    """g: generations rows. Returns one row per target with per-condition repeat summaries."""
    key = ["target_id", "generation_condition", "repeat"]
    if g.duplicated(key).any():
        raise ValueError("duplicate (target, condition, repeat) rows in generations.csv")
    unknown = sorted(set(g.generation_condition) - set(CONDITIONS))
    if unknown:
        raise ValueError(f"unknown generation_condition values: {unknown}")
    ok = g[g.parse_ok.astype(str).str.lower().isin(["true", "1"])]
    ids = g.drop_duplicates("target_id").set_index("target_id")[[c for c in ID_COLS if c != "target_id"]]
    out = ids.copy()
    for c in CONDITIONS:
        sub = ok[ok.generation_condition == c].groupby("target_id")["ai_pm25_ug_m3"]
        out[f"{c}_median_ug_m3"] = sub.median()
        out[f"{c}_min_ug_m3"] = sub.min()
        out[f"{c}_max_ug_m3"] = sub.max()
        out[f"{c}_n_parsed"] = sub.count().reindex(out.index).fillna(0).astype(int)
        out[f"{c}_n_requested"] = (g[g.generation_condition == c].groupby("target_id").size()
                                   .reindex(out.index).fillna(0).astype(int))
        out[f"{c}_prompt_sha256"] = (g[g.generation_condition == c].groupby("target_id")["prompt_sha256"]
                                     .agg(lambda s: ";".join(sorted(set(s)))))
    models = sorted(set(g.returned_model.dropna().astype(str)))
    out["returned_model"] = ";".join(models)
    out["requested_model"] = ";".join(sorted(set(g.requested_model.dropna().astype(str))))
    out["is_mock"] = bool(g.is_mock.astype(str).str.lower().isin(["true", "1"]).any())
    return out.reset_index()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("generations")
    ap.add_argument("out")
    ap.add_argument("--min-rows", type=int, default=500)
    ap.add_argument("--allow-mock", action="store_true", help="fixture runs only")
    a = ap.parse_args()
    g = pd.read_csv(a.generations)
    is_mock = g.is_mock.astype(str).str.lower().isin(["true", "1"])
    if is_mock.any() and not a.allow_mock:
        sys.exit("REFUSED: generations.csv contains mock rows; pass --allow-mock only for fixtures")
    if g.requested_model.nunique() != 1:
        sys.exit("REFUSED: more than one requested model in generations.csv")
    try:
        out = summarize(g)
    except ValueError as e:
        sys.exit(f"REFUSED: {e}")
    out.to_csv(a.out, index=False)
    n = len(out)
    parsed = sum(out[f"{c}_n_parsed"].sum() for c in CONDITIONS)
    print(f"{n} distinct target site-days, {len(g)} AI answers ({parsed} parsed) -> {a.out}")
    if n < a.min_rows:
        print(f"WARNING: fewer than {a.min_rows} distinct target site-days. TSA requires a data source with at "
              f"least 500 rows; do not count repeats of one target as separate observations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
