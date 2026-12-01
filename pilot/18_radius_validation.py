"""Step 18: historical check of the neighbor radius, BEFORE any AI output. v12.

Why (ChatGPT v11 audit, release gate 1): the confirmatory sizing gives 17 families
with an eligible smoke-supported USG+ day at 150 km and 22 at 200 km, and the
frozen guard needs 20. A wider radius admits more sparse-network targets, but
their neighbors sit farther away, which can change how IDW behaves. The team
must choose the radius on data that the confirmatory study never uses.

What it measures, on 2018-2020 West site-days only (pre-confirmatory years), with
the SAME rules as context_lib.neighbors (5 nearest other EPA sites, 10 km
minimum, at least 3 neighbors, IDW power 2 on rounded inputs):
  coverage   West site-days, smoke-supported USG+ site-days and region-days with
             >= 3 neighbors at each radius
  common     site-days eligible at BOTH radii: paired IDW miss and false-alarm
             rates (a wider radius changes only sites with fewer than 5 neighbors
             inside 150 km)
  added      site-days eligible only at the wider radius: count, IDW miss rate,
             ceiling share, nearest-neighbor distance
"Smoke-supported" = a Medium or Heavy NOAA HMS polygon over the site that day, as
in the primary metric. A vectorized copy of the neighbor rule is cross-checked
against context_lib.neighbors on a random subset; the run stops on any mismatch.

Usage: python 18_radius_validation.py site_days_2018_2020.csv.gz <hms_cache_dir> [--radii 150 200]
       [--rows radius_rows_smoke_usg.csv]
--rows (v13) also writes the smoke-supported USG+ West site-days with each radius's neighbor
count, IDW and highest neighbor, so figures/make_figures.py can draw the development-data
figure at any radius without rebuilding the comparator (2018-2020 only; no confirmatory year).
"""
import argparse
import os
import zipfile

import geopandas as gpd
import numpy as np
import pandas as pd

import context_lib
from context_lib import K, MIN_KM, MIN_NEIGHBORS, RANK, km

ap = argparse.ArgumentParser()
ap.add_argument("site_days")
ap.add_argument("hms_cache")
ap.add_argument("--radii", type=float, nargs="+", default=[150.0, 200.0])
ap.add_argument("--years", nargs="+", default=["2018", "2019", "2020"])
ap.add_argument("--out", default="radius_validation.csv")
ap.add_argument("--check", type=int, default=400, help="site-days cross-checked against context_lib")
ap.add_argument("--rows", default=None, help="v13: write smoke-supported USG+ rows for the figures")
a = ap.parse_args()
USG = 35.5
sd = pd.read_csv(a.site_days)
sd = sd[sd.date.str[:4].isin(a.years)].reset_index(drop=True)
print(f"{len(sd)} site-days {a.years}; West {int((sd.region == 'West').sum())}")


def plume(date, pts):
    zp = os.path.join(a.hms_cache, f"hms_smoke{date.replace('-', '')}.zip")
    if not os.path.exists(zp):
        return pd.Series(-1, index=pts.index)
    with zipfile.ZipFile(zp) as z:
        shp = [n for n in z.namelist() if n.endswith(".shp")][0]
    g = gpd.read_file(f"zip://{zp}!{shp}")
    if not len(g):
        return pd.Series(0, index=pts.index)
    g = (g.set_crs(4326) if g.crs is None else g).to_crs(4326)
    g = g.assign(rank=[RANK.get(str(v).strip().title(), 1) for v in g["Density"]])[["rank", "geometry"]]
    p = gpd.GeoDataFrame(geometry=gpd.points_from_xy(pts.lon, pts.lat), crs=4326, index=pts.index)
    j = gpd.sjoin(p, g, predicate="within", how="left")
    return j.groupby(level=0)["rank"].max().reindex(pts.index).fillna(0).astype(int)


rows = []
for date, day in sd.groupby("date"):
    w = day[day.region == "West"]
    if w.empty:
        continue
    D = km(w.lat.values[:, None], w.lon.values[:, None], day.lat.values[None, :], day.lon.values[None, :])
    same = w.site.to_numpy(dtype=object)[:, None] == day.site.to_numpy(dtype=object)[None, :]
    D = np.where(same, np.inf, D)
    pm = day.pm25.round(2).values
    dens = plume(date, w)
    rec = {"site": w.site.to_numpy(dtype=object), "date": date, "truth": w.pm25.to_numpy(float), "dens": dens.to_numpy()}
    for R in a.radii:
        ok = (D >= MIN_KM) & (D <= R)
        Dm = np.where(ok, D, np.inf)
        order = np.argsort(Dm, axis=1, kind="stable")[:, :K]
        dk = np.take_along_axis(Dm, order, axis=1)
        valid = np.isfinite(dk)
        n = valid.sum(axis=1)
        dr = np.where(valid, np.round(dk, 1), np.nan)
        v = np.where(valid, pm[order], np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            idw = np.nansum(v / dr ** 2, axis=1) / np.nansum(1 / dr ** 2, axis=1)
        tag = f"{R:g}"
        rec[f"n_{tag}"] = n
        rec[f"idw_{tag}"] = np.where(n > 0, idw, np.nan)
        rec[f"max_{tag}"] = np.where(n > 0, np.nanmax(np.where(valid, v, -np.inf), axis=1), np.nan)
        rec[f"near_{tag}"] = np.where(n > 0, dr[:, 0], np.nan)
    rows.append(pd.DataFrame(rec))
r = pd.concat(rows, ignore_index=True)

# cross-check the vectorized rule against context_lib.neighbors (the code every stage uses)
chk = r.sample(min(a.check, len(r)), random_state=2026)
by_date = {k: g for k, g in sd[sd.date.isin(chk.date.unique())].groupby("date")}
meta = sd.set_index(["site", "date"])
for R in a.radii:
    context_lib.MAX_KM = R
    tag = f"{R:g}"
    for x in chk.itertuples():
        lat, lon = meta.loc[(x.site, x.date), ["lat", "lon"]]
        nb, v = context_lib.neighbors(by_date[x.date], x.site, lat, lon)
        n = getattr(x, f"n_{tag}")
        assert len(nb) == n, (x.site, x.date, R, len(nb), n)
        if n:
            assert abs(v - getattr(x, f"idw_{tag}")) < 1e-9, (x.site, x.date, R)
print(f"cross-check against context_lib.neighbors: {len(chk)} site-days x {len(a.radii)} radii agree")

r["smoke"] = r.dens >= 2
r["usg"] = r.truth >= USG
r["unit"] = "West|" + r.date
out = []
r0, r1 = (f"{x:g}" for x in a.radii[:2])
for R in a.radii:
    tag = f"{R:g}"
    el = r[f"n_{tag}"] >= MIN_NEIGHBORS
    hi, lo = el & r.usg & r.smoke, el & ~r.usg & r.smoke
    flag = r[f"idw_{tag}"] >= USG
    out.append({"set": "all eligible", "radius_km": R, "west_site_days": int(el.sum()),
                "coverage_of_west_site_days": float(el.mean()),
                "smoke_usg_site_days": int(hi.sum()), "smoke_usg_region_days": int(r.loc[hi, "unit"].nunique()),
                "idw_miss_smoke_usg": float((~flag[hi]).mean()), "idw_false_alarm_smoke_below": float(flag[lo].mean()),
                "ceiling_share_of_smoke_usg": float((r.loc[hi, f"max_{tag}"] < USG).mean()),
                "median_nearest_km_smoke_usg": float(r.loc[hi, f"near_{tag}"].median())})
both = (r[f"n_{r0}"] >= MIN_NEIGHBORS) & (r[f"n_{r1}"] >= MIN_NEIGHBORS)
changed = both & ((r[f"idw_{r0}"] - r[f"idw_{r1}"]).abs() > 1e-9)
for R in a.radii[:2]:
    tag = f"{R:g}"
    hi, lo = both & r.usg & r.smoke, both & ~r.usg & r.smoke
    flag = r[f"idw_{tag}"] >= USG
    out.append({"set": f"eligible at both {r0} and {r1} km (paired)", "radius_km": R, "west_site_days": int(both.sum()),
                "smoke_usg_site_days": int(hi.sum()), "idw_miss_smoke_usg": float((~flag[hi]).mean()),
                "idw_false_alarm_smoke_below": float(flag[lo].mean()),
                "ceiling_share_of_smoke_usg": float((r.loc[hi, f"max_{tag}"] < USG).mean()),
                "site_days_whose_idw_changes": int(changed.sum()),
                "smoke_usg_whose_idw_changes": int((changed & r.usg & r.smoke).sum())})
added = (r[f"n_{r0}"] < MIN_NEIGHBORS) & (r[f"n_{r1}"] >= MIN_NEIGHBORS)
hi, lo = added & r.usg & r.smoke, added & ~r.usg & r.smoke
flag = r[f"idw_{r1}"] >= USG
out.append({"set": f"eligible only at {r1} km (added)", "radius_km": float(r1), "west_site_days": int(added.sum()),
            "smoke_usg_site_days": int(hi.sum()), "smoke_usg_region_days": int(r.loc[hi, "unit"].nunique()),
            "idw_miss_smoke_usg": float((~flag[hi]).mean()) if hi.any() else np.nan,
            "idw_false_alarm_smoke_below": float(flag[lo].mean()) if lo.any() else np.nan,
            "ceiling_share_of_smoke_usg": float((r.loc[hi, f"max_{r1}"] < USG).mean()) if hi.any() else np.nan,
            "median_nearest_km_smoke_usg": float(r.loc[hi, f"near_{r1}"].median()) if hi.any() else np.nan})
res = pd.DataFrame(out)
res.to_csv(a.out, index=False)
if a.rows:  # v13: development-year rows for figures/make_figures.py --dev-rows
    keep = ["site", "date", "truth"] + [f"{c}_{R:g}" for R in a.radii for c in ("n", "idw", "max", "near")]
    r.loc[r.smoke & r.usg, keep].to_csv(a.rows, index=False)
    print(f"{int((r.smoke & r.usg).sum())} smoke-supported USG+ rows written to {a.rows}")
pd.set_option("display.width", 250)
print(res.round(3).to_string(index=False))
print(f"\nWrote {a.out}. Historical IDW behavior only (no AI output); the radius decision is the team's.")
