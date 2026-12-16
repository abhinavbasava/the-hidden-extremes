"""Step 7: stratified confirmatory sample from the registry (PROPOSED, v11). PRIVATE output.

Adapted from the sampler ChatGPT proposed in its v10 audit (proposed_sampling.py),
with these changes:
  - reads the registry from 06_build_registry.py and its eligible_row column, so
    the neighbor, plume and year rules live in one place
  - refuses an AUTOMATED_PRE_ADJUDICATION registry unless --sizing-only, and
    then labels every output SIZING (a budget estimate, never the sample)
  - target IDs are a random permutation; ChatGPT's scaffold numbered them in
    family order (they never reach the model, but sorted IDs show strata to
    anyone reading the files)
  - writes a manifest: registry SHA-256, seed, caps, cell table, request count

Design (ChatGPT's four strata, per family): high or below the line, crossed
with ceiling (every eligible neighbor below 35.5) or not. Ceiling highs are a
census by default, because they are the cases IDW cannot flag. Every other cell
is a simple random sample of at most --cap rows without replacement. Each row
carries N_cell, n_cell, inclusion_probability = n/N and design_weight = N/n;
10_score.py uses design_weight for weighted within-family rates.

v14 (ChatGPT v13 audit): every cell also records idw_miss_N, the number of its N
frame site-days where IDW (rounded exactly as the scoring key rounds it) falls
below 35.5, and every sampled row carries cell_idw_miss_rate = idw_miss_N / N.
The scorer's known-frame estimator subtracts this EXACT frame IDW miss rate
from the design-weighted AI miss rate, so only the AI side is sampled.
--open-high-cap sets the cap for high cells that are not ceiling cells
("all" = census of every eligible high site-day); it defaults to --cap.

Usage: python 07_sample_confirmatory.py <registry_dir> <out_dir> --cap 20 --seed <seed>
           [--open-high-cap K|all] [--ceiling-high-cap K] [--sizing-only] [--arms 5 --repeats 3]
Choose caps and seed BEFORE any model output and record them in PROTOCOL_APPROVAL.md.
"""
import argparse
import hashlib
import io
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))
from protocol_lib import config_sha, load_config  # noqa: E402  (v12: one design configuration)

from registry_review_gate import KEYS as REVIEW_KEYS, HEX as REVIEW_HEX, no_duplicates  # noqa: E402

YEARS = load_config()["confirmatory_years"]

REQ = {"site", "date", "family_id", "episode_id", "region", "truth_pm25", "high", "ceiling",
       "eligible_row", "adjudication_source", "n_neighbors", "idw"}
USG = 35.5


def idw_miss(idw):
    """v14: IDW below the line, rounded exactly as 07_context.py writes baseline_idw (3 decimals).

    v16 (Gemini audit): EPA's AQI rules truncate daily PM2.5 to one decimal before comparing with a
    breakpoint. For a breakpoint on the 0.1 grid such as 35.5, truncate-then-compare equals comparing the raw
    value, so the only place this pipeline could disagree with EPA is the 3-decimal rounding of IDW: a value
    in [35.4995, 35.5) rounds up to 35.500. None exists in the 2018-2020 rows or the 2021-2025 frame (checked
    Dec 1, 2026); the sampler refuses if one ever appears, so the rule never decides a case silently."""
    v = pd.to_numeric(idw, errors="coerce").astype(float)
    amb = (v >= USG - 0.0005) & (v < USG)
    if amb.any():
        raise SystemExit(f"REFUSED: {int(amb.sum())} IDW value(s) in [35.4995, 35.5), where 3-decimal rounding and "
                         f"EPA's one-decimal truncation disagree; decide the rule before sampling")
    return np.round(v, 3) < USG


def sample(reg, cap, seed, ceiling_high_cap=None, open_high_cap="cap"):
    """open_high_cap: "cap" (same as cap), None (census) or a positive integer (v14)."""
    if open_high_cap == "cap":
        open_high_cap = cap
    if cap < 1 or any(c is not None and c < 1 for c in (ceiling_high_cap, open_high_cap)):
        raise ValueError("caps must be positive")
    missing = REQ - set(reg.columns)
    if missing:
        raise ValueError(f"registry lacks columns {sorted(missing)}")
    if reg.duplicated(["site", "date"]).any():
        raise ValueError("a site-date appears twice; resolve overlapping footprints first")
    f = reg[reg.eligible_row.astype(bool) & (reg.region == "West")].copy()
    if f.empty:
        raise ValueError("no eligible West rows")
    for c in ("site", "date", "family_id", "episode_id"):
        if f[c].isna().any() or f[c].astype(str).str.strip().eq("").any():
            raise ValueError(f"blank {c}")
    if (f.groupby("episode_id").family_id.nunique() > 1).any():
        raise ValueError("an episode is assigned to more than one family")
    if not f.date.astype(str).str[:4].astype(int).isin(YEARS).all():
        raise ValueError(f"rows outside the confirmatory years {YEARS}")
    if not np.isfinite(pd.to_numeric(f.idw, errors="coerce")).all():
        raise ValueError("an eligible row has no IDW value; the known-frame estimator needs IDW for every frame row")
    f = f.sort_values(["family_id", "high", "ceiling", "site", "date"]).reset_index(drop=True)
    rng = np.random.default_rng(seed)
    out, cells = [], []
    for (fam, high, ceil), g in f.groupby(["family_id", "high", "ceiling"], sort=True):
        N = len(g)
        lim = ceiling_high_cap if (high and ceil) else (open_high_cap if high else cap)
        n = N if lim is None else min(N, lim)
        pick = g.iloc[np.sort(rng.choice(N, n, replace=False))].copy()
        k_idw = int(idw_miss(g.idw).sum())  # v14: exact frame count over all N rows, not just the sample
        pick["N_cell"], pick["n_cell"] = N, n
        pick["inclusion_probability"], pick["design_weight"] = n / N, N / n
        pick["cell_idw_miss_rate"] = k_idw / N
        out.append(pick)
        cells.append({"family_id": fam, "high": bool(high), "ceiling": bool(ceil), "N": N, "n": n,
                      "idw_miss_N": k_idw})
    s = pd.concat(out, ignore_index=True)
    s["target_id"] = [f"C{i:05d}" for i in rng.permutation(len(s)) + 1]
    return s.sort_values("target_id").reset_index(drop=True), pd.DataFrame(cells)


def verify_registry_manifest(manifest_bytes, registry_bytes, source, population, expected_sha256):
    """Validate exact registry bytes and independently retained manifest digest."""
    digest = hashlib.sha256(manifest_bytes).hexdigest()
    man = json.loads(manifest_bytes.decode("utf-8"), object_pairs_hook=no_duplicates)
    if not isinstance(man, dict) or man.get("source") != source or man.get("population") != population:
        raise ValueError("registry manifest source or population differs")
    if man.get("private_registry_sha256") != hashlib.sha256(registry_bytes).hexdigest():
        raise ValueError("registry bytes differ from manifest")
    if source == "human":
        if not isinstance(expected_sha256, str) or not REVIEW_HEX.fullmatch(expected_sha256) or digest != expected_sha256:
            raise ValueError("human registry requires independently retained --registry-manifest-sha256")
        g = man.get("review_gate")
        if not isinstance(g, dict) or type(g.get("version")) is not int or g.get("version") != 1 or not isinstance(g.get("trust_sha256"), str) or not REVIEW_HEX.fullmatch(g["trust_sha256"]):
            raise ValueError("human registry lacks V2 review provenance")
        h = g.get("sha256")
        if not isinstance(h, dict) or set(h) != set(REVIEW_KEYS) or any(not isinstance(v, str) or not REVIEW_HEX.fullmatch(v) for v in h.values()):
            raise ValueError("human registry has invalid review input hashes")
        if man.get("design_config_sha256") != config_sha():
            raise ValueError("human registry configuration differs")
    elif source != "AUTOMATED_PRE_ADJUDICATION" or man.get("review_gate") is not None:
        raise ValueError("invalid automated sizing provenance")
    elif expected_sha256 is not None and digest != expected_sha256:
        raise ValueError("registry manifest digest mismatch")
    return digest, man


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("registry_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--cap", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--ceiling-high-cap", type=int, default=None)
    ap.add_argument("--open-high-cap", default=None,
                    help="v14: cap for non-ceiling high cells, or 'all' for a census; default = --cap")
    ap.add_argument("--sizing-only", action="store_true")
    ap.add_argument("--arms", type=int, default=5)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--registry-manifest-sha256", help="independently retained SHA256 of registry_manifest.json; required for human registry")
    a = ap.parse_args()
    rp = os.path.join(a.registry_dir, "PRIVATE_registry.csv.gz")
    with open(rp, "rb") as f:
        registry_bytes = f.read()
    reg = pd.read_csv(io.BytesIO(registry_bytes), compression="gzip")
    auto = (reg.adjudication_source != "human").any()
    if auto and not a.sizing_only:
        sys.exit("REFUSED: the registry is AUTOMATED_PRE_ADJUDICATION. Finish the human review and rebuild it, "
                 "or pass --sizing-only for a labeled budget estimate.")
    # v13 (ChatGPT v12 audit): every refusal before any file is written
    pops = sorted(reg.population.unique()) if "population" in reg else ["primary"]
    if len(pops) != 1:
        sys.exit(f"REFUSED: the registry mixes populations {pops}; sample each separately")
    try:
        sources = set(reg.adjudication_source.dropna())
        if reg.empty or reg.adjudication_source.isna().any() or len(sources) != 1:
            raise ValueError("registry mixes or lacks adjudication sources")
        with open(os.path.join(a.registry_dir, "registry_manifest.json"), "rb") as f:
            registry_manifest_bytes = f.read()
        registry_manifest_hash, registry_manifest = verify_registry_manifest(
            registry_manifest_bytes, registry_bytes, next(iter(sources)), pops[0], a.registry_manifest_sha256)
    except (OSError, ValueError) as e:
        sys.exit(f"REFUSED: {e}")
    if a.open_high_cap is None:
        ohc = "cap"
    elif str(a.open_high_cap).lower() == "all":
        ohc = None
    else:
        try:
            ohc = int(a.open_high_cap)
        except ValueError:
            sys.exit("REFUSED: --open-high-cap must be a positive integer or 'all'")
    try:
        s, cells = sample(reg, a.cap, a.seed, a.ceiling_high_cap, ohc)
    except ValueError as e:
        sys.exit(f"REFUSED: {e}")
    os.makedirs(a.out_dir, exist_ok=True)
    tag = "SIZING_" if a.sizing_only else "PRIVATE_"
    sp = os.path.join(a.out_dir, f"{tag}sample.csv")
    s.to_csv(sp, index=False)
    cp = os.path.join(a.out_dir, f"{tag}cells.csv")
    cells.to_csv(cp, index=False)
    n_req = len(s) * a.arms * a.repeats
    by = s.groupby(["high", "ceiling"]).agg(rows=("site", "size"), families=("family_id", "nunique"))
    man = {"label": "SIZING ONLY, pre-adjudication" if a.sizing_only else "confirmatory sample",
           "population": pops[0],
           "registry_sha256": hashlib.sha256(registry_bytes).hexdigest(), "seed": a.seed, "cap": a.cap,
           "registry_manifest_sha256": registry_manifest_hash,
           "review_trust_sha256": (registry_manifest["review_gate"]["trust_sha256"] if registry_manifest.get("review_gate") else None),
           "design_config_sha256": config_sha(),
           "sample_sha256": hashlib.sha256(open(sp, "rb").read()).hexdigest(),  # v12: binds sample to inputs
           "cells_sha256": hashlib.sha256(open(cp, "rb").read()).hexdigest(),
           "ceiling_high_cap": a.ceiling_high_cap,
           "open_high_cap": "all" if ohc is None else (a.cap if ohc == "cap" else ohc),
           "rows": len(s), "families": int(s.family_id.nunique()),
           "families_with_high": int(s[s.high].family_id.nunique()),
           "planned_requests": n_req, "arms": a.arms, "repeats": a.repeats}
    json.dump(man, open(os.path.join(a.out_dir, f"{tag}manifest.json"), "w"), indent=2)
    print(by.to_string())
    print(f"\n{man['label']}: {len(s)} site-days, {man['families']} families "
          f"({man['families_with_high']} with a high day), {n_req} planned AI requests "
          f"({a.arms} arms x {a.repeats} repeats). Outputs hold reference values: never give them to a model.")


if __name__ == "__main__":
    main()
