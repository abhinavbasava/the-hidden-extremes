"""Step 6: site-day registry for the confirmatory sample (PROPOSED, v11). PRIVATE output.

The confirmatory sampler needs every site-day that could be a target, high AND
below the line, tied to exactly one smoke episode and family, with the inputs a
method will see. The ChatGPT v10 audit asked for this before any generation.
This script builds it from the episode screen and writes counts by stratum so
the team can size the sample and the budget before choosing caps.

Footprint rule (PROPOSED; the team approves or changes it in PROTOCOL_APPROVAL.md):
  a West site-day belongs to episode E on date d if E has at least one high
  site-day on d and the site lies within --foot-km (default 150, the neighbor
  radius) of one of them. A site-date inside two footprints goes to the episode
  whose nearest same-day high site is closest (ties: the lower episode number),
  and the conflict is counted. Low days are never assigned by date alone.
Row eligibility (same rules as the pilot):
  Medium or Heavy HMS plume over the site that day; 3 to 5 neighbors 10-150 km
  away, other sites only (every instrument at the target site is held out);
  a finite reference value.
Strata written for each row: high (truth >= 35.5) and ceiling (every eligible
neighbor below 35.5, so IDW cannot flag the day).

Episodes come from the human review when every decision is filled in
(decision = include / exclude). Before review, --automated uses the screen's
eligible flag, and every output says AUTOMATED_PRE_ADJUDICATION: those counts
size the work; they are not the confirmatory sample.

Also writes an exclusion ledger (after the ChatGPT v10 audit): every West
Medium/Heavy-plume high site-day, kept or not, with the size of its screening
group and its ceiling flag, so the population statement can say exactly which
extremes the three-site rule leaves out.

Outputs contain reference values: never give them to a generating process.

Usage: python 06_build_registry.py site_days.csv.gz candidate_smoke_episodes_v2.csv
           site_days_episode.csv.gz review_sheet.csv <hms_cache_dir> <out_dir> [--automated]
"""
import argparse
import hashlib
import os
import sys
import zipfile

import geopandas as gpd
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))
import context_lib  # noqa: E402
from context_lib import km, neighbors  # noqa: E402

ap = argparse.ArgumentParser()
for name in ("site_days", "episodes", "episode_map", "review", "hms_cache", "out_dir"):
    ap.add_argument(name)
ap.add_argument("--automated", action="store_true", help="use the screen's eligible flag before human review")
ap.add_argument("--foot-km", type=float, default=150.0)
ap.add_argument("--min-neighbors", type=int, default=3, help="pilot rule: 3 (a team decision; see README)")
ap.add_argument("--max-km", type=float, default=context_lib.MAX_KM, help="pilot rule: 150")
a = ap.parse_args()
context_lib.MAX_KM = a.max_km  # neighbors() reads the module's radius at call time
MIN_KM, MAX_KM = context_lib.MIN_KM, a.max_km
USG, RANK = 35.5, {"Light": 1, "Medium": 2, "Heavy": 3}
os.makedirs(a.out_dir, exist_ok=True)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


sd = pd.read_csv(a.site_days)
ep = pd.read_csv(a.episodes)
emap = pd.read_csv(a.episode_map)
rv = pd.read_csv(a.review)
dec = rv.decision.fillna("").astype(str).str.strip().str.lower()
if (dec != "").all():
    keep_ids = set(rv.episode_id[dec == "include"])
    source = "human"
elif a.automated:
    keep_ids = set(ep.episode_id[ep.eligible & (ep.region == "West")])
    source = "AUTOMATED_PRE_ADJUDICATION"
else:
    sys.exit(f"REFUSED: {int((dec == '').sum())} of {len(rv)} review decisions are blank. Finish the review, "
             "or pass --automated for a sizing run that is clearly labeled pre-adjudication.")
ep = ep[ep.episode_id.isin(keep_ids)].copy()
print(f"{len(ep)} episodes in {ep.family_id.nunique()} families ({source})")

# ---------- HMS plume density at a point, from the cached daily shapefiles ----------
_hms = {}


def plumes(date):
    if date not in _hms:
        zp = os.path.join(a.hms_cache, f"hms_smoke{date.replace('-', '')}.zip")
        if not os.path.exists(zp):
            _hms[date] = None
        else:
            with zipfile.ZipFile(zp) as z:
                shp = [n for n in z.namelist() if n.endswith(".shp")][0]
            g = gpd.read_file(f"zip://{zp}!{shp}")
            _hms[date] = (g.set_crs(4326) if g.crs is None else g.to_crs(4326))
    return _hms[date]


def density(date, pts):
    g = plumes(date)
    if g is None:
        return pd.Series(-1, index=pts.index)  # -1 = no HMS file: unknown, never "no plume"
    if not len(g):
        return pd.Series(0, index=pts.index)
    if "Density" not in g.columns:  # a plume with no density field counts as Light, as in step 2
        g = g.assign(Density="Light")
    p = gpd.GeoDataFrame(pts[[]], geometry=gpd.points_from_xy(pts.lon, pts.lat), crs=4326)
    j = gpd.sjoin(p, g[["Density", "geometry"]], predicate="within", how="left")
    r = j.Density.astype(str).str.strip().str.title().map(RANK).fillna(0)
    return r.groupby(level=0).max().reindex(pts.index).fillna(0).astype(int)


# ---------- footprint: candidate site-days for each kept episode ----------
highs = emap[emap.episode_id.isin(keep_ids)]
sd_by_date = {k: g for k, g in sd.groupby("date")}
cand = []
for date, hd in highs.groupby("date"):
    day = sd_by_date.get(date)
    if day is None:
        continue
    w = day[day.region == "West"]
    for eid, he in hd.groupby("episode_id"):
        dist = np.min(np.stack([km(r.lat, r.lon, w.lat.values, w.lon.values) for r in he.itertuples()]), axis=0)
        inside = w[dist <= a.foot_km].assign(episode_id=eid, dist_to_episode_high_km=dist[dist <= a.foot_km])
        cand.append(inside)
cand = pd.concat(cand, ignore_index=True)
cand["_num"] = cand.episode_id.str[1:].astype(int)
n_raw = len(cand)
cand = cand.sort_values(["site", "date", "dist_to_episode_high_km", "_num"])
dup = cand.duplicated(["site", "date"], keep=False)
conflicts = int(cand[dup].drop_duplicates(["site", "date"]).shape[0])
reg = cand.drop_duplicates(["site", "date"], keep="first").drop(columns="_num").reset_index(drop=True)
reg = reg.merge(ep[["episode_id", "family_id"]], on="episode_id", how="left")

# ---------- plume, neighbors, strata ----------
parts = []
for date, g in reg.groupby("date"):
    g = g.copy()
    g["hms_density"] = density(date, g)
    day = sd_by_date[date]
    nn, mx, idw = [], [], []
    for r in g.itertuples():
        nb, v = neighbors(day, r.site, r.lat, r.lon)
        nn.append(len(nb))
        mx.append(max(n["pm25"] for n in nb) if nb else np.nan)
        idw.append(v if v is not None else np.nan)
    g["n_neighbors"], g["max_neighbor"], g["idw"] = nn, mx, idw
    parts.append(g)
reg = pd.concat(parts, ignore_index=True).rename(columns={"pm25": "truth_pm25"})
reg["hms_medium_heavy"] = reg.hms_density >= 2
reg["high"] = reg.truth_pm25 >= USG
reg["ceiling"] = reg.max_neighbor < USG
reg["adjudicated_wildfire"] = source == "human"
reg["adjudication_source"] = source
reg["year_ok"] = reg.date.str[:4].astype(int).between(2021, 2025)
reg["eligible_row"] = (reg.hms_medium_heavy & reg.n_neighbors.between(a.min_neighbors, 5) & np.isfinite(reg.truth_pm25)
                       & reg.year_ok)
assert not reg.duplicated(["site", "date"]).any()
assert reg.groupby("episode_id").family_id.nunique().max() == 1

excl = pd.DataFrame([
    {"step": "site-days inside any kept episode footprint (before de-duplication)", "rows": n_raw},
    {"step": "site-dates inside two or more footprints (assigned to the nearest)", "rows": conflicts},
    {"step": "unique site-dates in the registry", "rows": len(reg)},
    {"step": "no HMS file for the date (plume unknown)", "rows": int((reg.hms_density < 0).sum())},
    {"step": "no Medium/Heavy plume over the site", "rows": int((reg.hms_density.between(0, 1)).sum())},
    {"step": f"fewer than {a.min_neighbors} eligible neighbors within {MAX_KM:g} km", "rows": int((reg.n_neighbors < a.min_neighbors).sum())},
    {"step": "outside 2021-2025", "rows": int((~reg.year_ok).sum())},
    {"step": "ELIGIBLE rows", "rows": int(reg.eligible_row.sum())},
])
el = reg[reg.eligible_row]
cells = (el.groupby(["family_id", "high", "ceiling"]).size().rename("N").reset_index())
tot = (el.groupby(["high", "ceiling"]).agg(N=("site", "size"), families=("family_id", "nunique")).reset_index())

reg.to_csv(os.path.join(a.out_dir, "PRIVATE_registry.csv.gz"), index=False, compression="gzip")
cells.to_csv(os.path.join(a.out_dir, "registry_cells.csv"), index=False)
tot.to_csv(os.path.join(a.out_dir, "registry_strata.csv"), index=False)
excl.to_csv(os.path.join(a.out_dir, "registry_exclusions.csv"), index=False)

# ---------- exclusion ledger: which West smoky extremes does the screen leave out? ----------
allh = emap.merge(pd.read_csv(a.episodes)[["episode_id", "eligible", "n_sites", "smoke_evidence"]], on="episode_id")
allh = allh[(allh.region == "West") & (allh.hms_density >= 2)].copy()
mx = []
for r in allh.itertuples():
    nb, _ = neighbors(sd_by_date[r.date], r.site, r.lat, r.lon)
    mx.append((len(nb), max(n["pm25"] for n in nb) if nb else np.nan))
allh["n_neighbors"], allh["max_neighbor"] = zip(*mx)
allh["ceiling"] = allh.max_neighbor < USG
allh["kept_by_screen"] = allh.episode_id.isin(set(pd.read_csv(a.episodes).query("eligible").episode_id))
allh["why_excluded"] = np.where(allh.kept_by_screen, "",
                                np.where(allh.n_sites < 3, "group has 1-2 high sites",
                                         "plume share below 50% (smoke evidence partial)"))
allh["target_eligible"] = allh.n_neighbors.between(a.min_neighbors, 5)
allh["eligible_ceiling"] = allh.target_eligible & allh.ceiling
led = (allh.groupby(["kept_by_screen", "why_excluded"])
       .agg(high_site_days=("site", "size"), with_enough_neighbors=("target_eligible", "sum"),
            ceiling_days_with_enough_neighbors=("eligible_ceiling", "sum"),
            screening_groups=("episode_id", "nunique")).reset_index())
led["ceiling_share_of_eligible"] = (led.ceiling_days_with_enough_neighbors / led.with_enough_neighbors).round(3)
led.to_csv(os.path.join(a.out_dir, "exclusion_ledger.csv"), index=False)

fam_hi = el[el.high].family_id.nunique()
print(f"FAMILIES WITH AT LEAST ONE ELIGIBLE HIGH SITE-DAY: {fam_hi} (the guard needs 20)")
meta = {"source": source, "foot_km": a.foot_km, "neighbor_km": [MIN_KM, MAX_KM], "min_neighbors": a.min_neighbors,
        "families_with_eligible_high": int(fam_hi),
        "inputs_sha256": {os.path.basename(p): sha(p) for p in (a.site_days, a.episodes, a.episode_map, a.review)}}
pd.Series(meta).to_json(os.path.join(a.out_dir, "registry_manifest.json"), indent=2)
pd.set_option("display.width", 200)
print(excl.to_string(index=False))
print("\nEligible rows by stratum:\n" + tot.to_string(index=False))
print("\nExclusion ledger (West, Medium/Heavy plume, high site-days):\n" + led.to_string(index=False))
print(f"\nWrote {a.out_dir}. Label: {source}. PRIVATE_registry.csv.gz holds reference values.")
