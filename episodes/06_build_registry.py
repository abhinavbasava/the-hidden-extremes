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
(decision = keep / merge_with:<id> / exclude; v12 validates every row). Before review, --automated uses the screen's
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
import io
import json
import os
import re
import sys
import zipfile

import geopandas as gpd
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))
import context_lib  # noqa: E402
from context_lib import km, neighbors  # noqa: E402
from protocol_lib import config_sha, load_config, signed  # noqa: E402
from review_lib import canonical_http_url  # noqa: E402
from registry_review_gate import authorize_registry, parse_csv  # noqa: E402

CFG = load_config()
ap = argparse.ArgumentParser()
for name in ("site_days", "episodes", "episode_map", "review", "hms_cache", "out_dir"):
    ap.add_argument(name)
ap.add_argument("--automated", action="store_true", help="use the screen's eligible flag before human review")
ap.add_argument("--population", choices=["primary", "supplement"], default="primary",
                help="v12: supplement = the separately reviewed localized-extremes roster (08_supplement_candidates.py)")
ap.add_argument("--exclude-registry", default=None,
                help="v13: a registry folder whose site-dates this one must not contain (the primary, for the supplement)")
# v12: the rules come from pilot/design_config.json; these overrides exist only for labeled sizing runs
ap.add_argument("--foot-km", type=float, default=CFG["footprint_km"])
ap.add_argument("--min-neighbors", type=int, default=CFG["min_neighbors"])
ap.add_argument("--max-km", type=float, default=CFG["neighbor_max_km"])
ap.add_argument("--review-bundle", help="private V2 roster, reviews, locks, resolution and trust manifest")
ap.add_argument("--review-trust-sha256", help="independently retained SHA256 of trust.json")
a = ap.parse_args()
OVERRIDE = (a.foot_km, a.min_neighbors, a.max_km) != (CFG["footprint_km"], CFG["min_neighbors"], CFG["neighbor_max_km"])
if a.population == "supplement" and not a.automated and not a.exclude_registry:
    sys.exit("REFUSED: a reviewed supplement registry needs --exclude-registry <primary registry folder>, so no "
             "site-day belongs to both populations (v13)")
if OVERRIDE and not a.automated:
    sys.exit("REFUSED: radius, footprint or neighbor minimum differ from pilot/design_config.json. Change the config "
             "(and rebuild every stage), or use --automated for a labeled sizing run.")
context_lib.MAX_KM = a.max_km  # neighbors() reads the module's radius at call time
MIN_KM, MAX_KM = context_lib.MIN_KM, a.max_km
USG, RANK = CFG["usg_threshold"], {"Light": 1, "Medium": 2, "Heavy": 3}
try:
    snapshots, review_gate_meta = authorize_registry(a.automated, a.population, a.review_bundle,
                                                      a.review_trust_sha256, a.review, a.episodes)
except (OSError, ValueError) as exc:
    sys.exit(f"REFUSED: review validation: {exc}")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


sd = pd.read_csv(a.site_days)
ep = pd.read_csv(io.BytesIO(snapshots['candidates.csv'])) if snapshots is not None else pd.read_csv(a.episodes)
ep0 = ep.copy()  # exact candidate snapshot for the exclusion ledger
emap = pd.read_csv(a.episode_map)
emap0 = emap.copy()  # original candidate IDs, for the exclusion ledger
rv = parse_csv(snapshots['merged.csv']) if snapshots is not None else None
# ---------- v12: strict review validation (ChatGPT v11 audit; and the v11 bug below) ----------
# v11 kept only rows marked "include", a word the review sheet never uses (its grammar is
# keep | merge_with:<id> | split:<dates> | exclude), so a correct review would have dropped every
# episode, and any typo became an exclusion. Now every row must pass, or nothing is built.
VALID = re.compile(r"^(keep|exclude|merge_with:e\d{3}|split:.+)$")


def norm(x):
    return "" if pd.isna(x) else str(x).strip().lower()


def canonical_source_url(value):
    return canonical_http_url(value)


def validate_review(rv, ep_all):
    probs = []
    roster = set(ep_all.episode_id[ep_all.eligible])
    ids = rv.episode_id.astype(str)
    if ids.duplicated().any():
        probs.append(f"duplicate episode IDs in the review: {sorted(ids[ids.duplicated()])}")
    if set(ids) != roster:
        probs.append(f"review roster differs from the eligible candidates: missing {sorted(roster - set(ids))}, "
                     f"unexpected {sorted(set(ids) - roster)}")
    final = {r.episode_id: norm(r.decision) for r in rv.itertuples()}
    fam0 = ep_all.set_index("episode_id").family_id
    region0 = ep_all.set_index("episode_id").region
    for r in rv.itertuples():
        e, d, A, B, agree = r.episode_id, norm(r.decision), norm(r.reviewer_A), norm(r.reviewer_B), norm(r.agreement)
        if not VALID.match(d):
            probs.append(f"{e}: decision {d!r} is not keep, exclude, merge_with:<id> or split:<dates>")
        if d.startswith("split:"):
            probs.append(f"{e}: split is not automated; edit the candidate episodes, rerun steps 3-5, review again")
        if not (VALID.match(A) and VALID.match(B)):
            probs.append(f"{e}: reviewer_A and reviewer_B must each hold that partner's own independent decision")
        if agree not in ("yes", "no"):
            probs.append(f"{e}: agreement must be yes or no")
        elif (A == B) != (agree == "yes"):
            probs.append(f"{e}: agreement says {agree!r} but the two reviewer decisions {'match' if A == B else 'differ'}")
        if agree == "no" and not norm(r.resolved_note):
            probs.append(f"{e}: reviewers disagreed and resolved_note is blank")
        if agree == "yes" and d != A:
            probs.append(f"{e}: final decision differs from the decision both reviewers made")
        if not norm(r.decision_reason):
            probs.append(f"{e}: decision_reason is blank")
        gc = norm(r.ground_consistent)
        if gc not in ("yes", "no", "unclear"):
            probs.append(f"{e}: ground_consistent must be yes, no or unclear")
        is_west = norm(region0.get(e, "")) == "west"
        if not is_west:
            # The four Southeast candidates are scope exclusions, not smoke adjudications.
            if d != "exclude":
                probs.append(f"{e}: non-West primary-scope candidate must be excluded, not adjudicated as {d!r}")
            if gc != "unclear":
                probs.append(f"{e}: non-West scope exclusion must keep ground_consistent='unclear', not a smoke finding")
        if d == "keep" or d.startswith("merge_with:"):
            # Both independent reviewers must each have read two distinct sources. The script
            # validates URL structure and distinctness; it cannot certify source independence or truth.
            if gc != "yes":
                probs.append(f"{e}: kept or merged while ground_consistent is {gc or 'blank'!r} (must be yes)")
            for col in ("reviewer_A_source_urls", "reviewer_B_source_urls"):
                if col not in rv.columns:
                    probs.append(f"{e}: missing {col}; regenerate the merged sheet with v16.1 09_merge_reviews.py")
                    continue
                urls = [u for u in re.split(r"[\s,;|]+", str(getattr(r, col, "") or "")) if u and u.lower() != "nan"]
                normalized = [canonical_source_url(u) for u in urls]
                if len([u for u in normalized if u]) < 2 or len(set(u for u in normalized if u)) < 2:
                    probs.append(f"{e}: {col} needs two distinct valid source URLs actually reviewed by that partner")
                if any(u is None for u in normalized):
                    probs.append(f"{e}: {col} contains a non-http(s) or malformed URL")
        if "reviewer_A_signed" in rv.columns:  # v13: each partner's date and initials
            sig = {}
            for col in ("reviewer_A_signed", "reviewer_B_signed"):
                ok, val = signed(str(getattr(r, col, "") or ""))
                if not ok:
                    probs.append(f"{e}: {col} {val}")
                else:
                    sig[col] = val
            if len(sig) == 2 and sig["reviewer_A_signed"] == sig["reviewer_B_signed"]:
                probs.append(f"{e}: reviewer_A_signed and reviewer_B_signed carry the same initials")
        else:
            probs.append(f"{e}: the sheet lacks reviewer_A_signed and reviewer_B_signed (rerun 05_review_sheet.py, v13)")
        if d.startswith("merge_with:"):
            tgt = d.split(":", 1)[1].upper()
            if final.get(tgt) != "keep":
                probs.append(f"{e}: merge target {tgt} is not a kept episode")
        if e in fam0.index and str(r.family_id) != str(fam0[e]) and "family" not in (norm(r.resolved_note) + norm(r.decision_reason)):
            probs.append(f"{e}: family changed from {fam0[e]} to {r.family_id} without a written reason")
    return probs


episode_of = {}  # candidate episode -> final episode (merges)
if not a.automated:
    if OVERRIDE:
        sys.exit("REFUSED: a reviewed registry must use pilot/design_config.json exactly.")
    bad = validate_review(rv, ep)
    if bad:
        sys.exit("REFUSED: the review sheet is not complete and consistent:\n  " + "\n  ".join(bad))
    for r in rv.itertuples():
        d = norm(r.decision)
        if d == "keep":
            episode_of[r.episode_id] = r.episode_id
        elif d.startswith("merge_with:"):
            episode_of[r.episode_id] = d.split(":", 1)[1].upper()
    keep_ids = set(episode_of)
    ep = ep.drop(columns="family_id").merge(rv[["episode_id", "family_id"]], on="episode_id")  # reviewed families
    source = "human"
else:
    keep_ids = set(ep.episode_id[ep.eligible & (ep.region == "West")])
    source = "AUTOMATED_PRE_ADJUDICATION"
ep = ep[ep.episode_id.isin(keep_ids)].copy()
if episode_of:  # merged episodes take the target's ID and family
    emap = emap.assign(episode_id=emap.episode_id.map(episode_of).fillna(emap.episode_id))
    ep = ep[ep.episode_id.isin(set(episode_of.values()))]
    keep_ids = set(ep.episode_id)
if not len(ep):
    sys.exit("REFUSED: no retained episodes; no registry can be built.")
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
n_cross = 0
if a.exclude_registry:  # v13: the primary takes precedence; a site-date never sits in both populations
    other = pd.read_csv(os.path.join(a.exclude_registry, "PRIVATE_registry.csv.gz"), usecols=["site", "date"])
    taken = set(zip(other.site.astype(str), other.date.astype(str)))
    clash = pd.Series([(str(s), str(d)) in taken for s, d in zip(reg.site, reg.date)], index=reg.index)
    n_cross = int(clash.sum())
    reg = reg[~clash].reset_index(drop=True)
reg = reg.merge(ep[["episode_id", "family_id"]], on="episode_id", how="left")

# ---------- plume, neighbors, strata ----------
parts = []
for date, g in reg.groupby("date"):
    g = g.copy()
    g["hms_density"] = density(date, g)
    day = sd_by_date[date]
    nn, mx, idw, neighbor_ids, neighbor_distances = [], [], [], [], []
    for r in g.itertuples():
        nb, v = neighbors(day, r.site, r.lat, r.lon)
        nn.append(len(nb))
        mx.append(max(n["pm25"] for n in nb) if nb else np.nan)
        idw.append(v if v is not None else np.nan)
        neighbor_ids.append(json.dumps([n["site_id"] for n in nb], separators=(",", ":")))
        neighbor_distances.append(json.dumps([n["km"] for n in nb], separators=(",", ":")))
    g["n_neighbors"], g["max_neighbor"], g["idw"] = nn, mx, idw
    # Private registry provenance: enables target AND neighbor instrument sensitivity audits.
    g["neighbor_site_ids"] = neighbor_ids
    g["neighbor_distances_km"] = neighbor_distances
    parts.append(g)
reg = pd.concat(parts, ignore_index=True).rename(columns={"pm25": "truth_pm25"})
reg["hms_medium_heavy"] = reg.hms_density >= 2
reg["high"] = reg.truth_pm25 >= USG
reg["ceiling"] = reg.max_neighbor < USG
reg["adjudicated_wildfire"] = source == "human"
reg["adjudication_source"] = source
reg["population"] = a.population  # v12: never pooled across populations
reg["year_ok"] = reg.date.str[:4].astype(int).isin(CFG["confirmatory_years"])
reg["eligible_row"] = (reg.hms_medium_heavy & reg.n_neighbors.between(a.min_neighbors, CFG["neighbors_k"]) & np.isfinite(reg.truth_pm25)
                       & reg.year_ok)
assert not reg.duplicated(["site", "date"]).any()
assert reg.groupby("episode_id").family_id.nunique().max() == 1

excl = pd.DataFrame([
    {"step": "site-days inside any kept episode footprint (before de-duplication)", "rows": n_raw},
    {"step": "site-dates inside two or more footprints (assigned to the nearest)", "rows": conflicts},
    {"step": "site-dates already in the excluded registry (other population takes precedence)", "rows": n_cross},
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

# ---------- exclusion ledger: which West smoky extremes does the screen leave out? ----------
allh = emap0.merge(ep0[["episode_id", "eligible", "n_sites", "smoke_evidence"]], on="episode_id")
allh = allh[(allh.region == "West") & (allh.hms_density >= 2)].copy()
mx = []
for r in allh.itertuples():
    nb, _ = neighbors(sd_by_date[r.date], r.site, r.lat, r.lon)
    mx.append((len(nb), max(n["pm25"] for n in nb) if nb else np.nan))
allh["n_neighbors"], allh["max_neighbor"] = zip(*mx)
allh["ceiling"] = allh.max_neighbor < USG
allh["kept_by_screen"] = allh.episode_id.isin(set(ep0.query("eligible").episode_id))
allh["why_excluded"] = np.where(allh.kept_by_screen, "",
                                np.where(allh.n_sites < 3, "group has 1-2 high sites",
                                         "plume share below 50% (smoke evidence partial)"))
allh["target_eligible"] = allh.n_neighbors.between(a.min_neighbors, CFG["neighbors_k"])
allh["eligible_ceiling"] = allh.target_eligible & allh.ceiling
led = (allh.groupby(["kept_by_screen", "why_excluded"])
       .agg(high_site_days=("site", "size"), with_enough_neighbors=("target_eligible", "sum"),
            ceiling_days_with_enough_neighbors=("eligible_ceiling", "sum"),
            screening_groups=("episode_id", "nunique")).reset_index())
led["ceiling_share_of_eligible"] = (led.ceiling_days_with_enough_neighbors / led.with_enough_neighbors).round(3)
if a.population == "supplement":  # the roster file marks supplement candidates eligible: say so plainly
    led = led.rename(columns={"kept_by_screen": "on_supplement_roster"})
fam_hi = el[el.high].family_id.nunique()
print(f"FAMILIES WITH AT LEAST ONE ELIGIBLE HIGH SITE-DAY: {fam_hi} (the guard needs 20)")
meta = {"source": source, "population": a.population, "foot_km": a.foot_km, "neighbor_km": [MIN_KM, MAX_KM], "min_neighbors": a.min_neighbors,
        "design_config_sha256": config_sha() if not OVERRIDE else "OVERRIDDEN (sizing run)",
        "merges": {k: v for k, v in episode_of.items() if k != v},
        "excluded_registry_sha256": (sha(os.path.join(a.exclude_registry, "PRIVATE_registry.csv.gz"))
                                     if a.exclude_registry else None),
        "site_dates_removed_as_other_population": n_cross,
        "families_with_eligible_high": int(fam_hi),
        "review_gate": review_gate_meta,
        "inputs_sha256": {os.path.basename(p): (review_gate_meta["sha256"]["candidates.csv"] if review_gate_meta and p == a.episodes else
                          review_gate_meta["sha256"]["merged.csv"] if review_gate_meta and p == a.review else sha(p))
                          for p in (a.site_days, a.episodes, a.episode_map, a.review)}}
if os.path.exists(a.out_dir) and os.listdir(a.out_dir):
    sys.exit("REFUSED: registry output directory is not empty; use a fresh directory")
os.makedirs(a.out_dir, exist_ok=True)
registry_path = os.path.join(a.out_dir, "PRIVATE_registry.csv.gz")
reg.to_csv(registry_path, index=False, compression="gzip")
meta["private_registry_sha256"] = sha(registry_path)
cells.to_csv(os.path.join(a.out_dir, "registry_cells.csv"), index=False)
tot.to_csv(os.path.join(a.out_dir, "registry_strata.csv"), index=False)
excl.to_csv(os.path.join(a.out_dir, "registry_exclusions.csv"), index=False)
led.to_csv(os.path.join(a.out_dir, "exclusion_ledger.csv"), index=False)
pd.Series(meta).to_json(os.path.join(a.out_dir, "registry_manifest.json"), indent=2)
pd.set_option("display.width", 200)
print(excl.to_string(index=False))
print("\nEligible rows by stratum:\n" + tot.to_string(index=False))
print("\nExclusion ledger (West, Medium/Heavy plume, high site-days):\n" + led.to_string(index=False))
print(f"\nWrote {a.out_dir}. Label: {source}. PRIVATE_registry.csv.gz holds reference values.")
