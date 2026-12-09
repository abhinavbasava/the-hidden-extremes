"""Step 21: method-code-based target AND neighbor method-class audit (v16.1).

Uses the dated EPA AQS method-code map in episodes/aqs_88101_method_classes.csv.
Unknown PM2.5 method codes stop the audit; Method Name substring guessing is not
allowed. The primary reference remains the median of POC-level daily values.

The 0.75/0.60/0.50 T640-only multipliers below are illustrative stress scenarios,
not validated corrections or universal calibration factors. A full non-T640
sensitivity reselects the target reference and the neighbor network, then reports
aggregate counts only for the confirmatory frame. It does not re-score AI answers:
that would require regenerating prompts from the changed neighbor values.

Usage:
  python pilot/21_truth_instrument_audit.py --aqs daily_88101_YYYY.csv ... \
      --dev-rows pilot/radius_rows_smoke_usg.csv [--registry PRIVATE_registry.csv.gz] \
      --out pilot/truth_instrument [--radius 150]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EPISODES = os.path.join(HERE, "..", "episodes")
sys.path.insert(0, EPISODES)
from aqs_method_lib import (DEFAULT_MAP, EPA_METHODS_URL, EPA_METHODS_SNAPSHOT,
                            classify_method_code, load_method_classes)  # noqa: E402
from reference_lib import (ALL_STATES, EXCLUDED_METHODS, WEST, haversine_km, non_t640_neighbors,
                           read_poc_days, site_day_table, threshold_status, truth_class)  # noqa: E402

METHOD_CLASSES = load_method_classes()


def instrument_class(method_code):
    """Compatibility helper; classification is by official numeric AQS Method Code."""
    return classify_method_code(method_code, METHOD_CLASSES)

USG = 35.5


def class_table(df, label):
    rows = []
    for name, sub in df.groupby("truth_class"):
        rows.append({"set": label, "truth_method_classes": name, "site_days": len(sub),
                     "share": len(sub) / len(df) if len(df) else np.nan})
    return pd.DataFrame(rows)


def _neighbor_audit(reg, sd, radius, min_km, k, min_neighbors):
    required = {"neighbor_site_ids", "neighbor_distances_km", "n_neighbors", "ceiling", "lat", "lon", "site", "date"}
    missing_columns = required - set(reg.columns)
    if missing_columns:
        raise ValueError(f"registry lacks required neighbor provenance columns: {sorted(missing_columns)}; rebuild it with v16.1")
    lookup = sd.set_index(["site", "date"])
    # Registry construction selects neighbors from the complete 15-state source table.
    # Keep that same geographic universe for validation and non-T640 reselection.
    by_date = {str(d): g for d, g in sd.groupby("date")}
    rows, sensitivity = [], []
    no_non_t640_target = 0
    insufficient_non_t640_neighbors = 0
    for r in reg.itertuples():
        date = str(r.date)
        try:
            neighbor_ids = json.loads(r.neighbor_site_ids)
            neighbor_distances = json.loads(r.neighbor_distances_km)
        except Exception as exc:
            raise ValueError(f"invalid neighbor provenance JSON for {r.site} {date}: {exc}") from exc
        if not isinstance(neighbor_ids, list) or not isinstance(neighbor_distances, list):
            raise ValueError(f"neighbor IDs/distances must be JSON lists for {r.site} {date}")
        if len(neighbor_ids) != len(neighbor_distances) or len(neighbor_ids) != int(r.n_neighbors):
            raise ValueError(f"neighbor ID/distance/count mismatch for {r.site} {date}")
        ids = list(map(str, neighbor_ids))
        if len(set(ids)) != len(ids) or str(r.site) in set(ids):
            raise ValueError(f"duplicate or self-neighbor in registry for {r.site} {date}")
        day = by_date.get(date)
        if day is None:
            raise ValueError(f"no source site-days available for registry date {date}")
        candidates = day[day.site != str(r.site)].copy()
        candidates["dist_raw"] = haversine_km(float(r.lat), float(r.lon),
                                                candidates.lat.to_numpy(), candidates.lon.to_numpy())
        candidates = candidates[(candidates.dist_raw >= min_km) & (candidates.dist_raw <= radius)]
        candidates = candidates.nsmallest(k, "dist_raw")
        expected_ids = candidates.site.astype(str).tolist()
        expected_distances = candidates.dist_raw.round(1).astype(float).tolist()
        try:
            stored_distances = np.asarray(neighbor_distances, dtype=float)
        except (TypeError, ValueError):
            raise ValueError(f"non-numeric neighbor distance for {r.site} {date}") from None
        if expected_ids != ids or not np.allclose(expected_distances, stored_distances, rtol=0, atol=1e-9):
            raise ValueError(f"stored neighbor IDs/distances do not reproduce from the frozen source frame for {r.site} {date}")

        neighbor_classes = []
        missing = []
        for site in ids:
            key = (site, date)
            if key not in lookup.index:
                missing.append(site)
            else:
                neighbor_classes.append(str(lookup.loc[key, "truth_class"]))
        if missing:
            raise ValueError(f"selected neighbors lack method metadata for {r.site} {date}: {missing[:5]}")
        n_t640 = sum("T640" in c for c in neighbor_classes)
        rows.append({"target_truth_class": str(r.truth_class), "n_neighbors": len(ids),
                     "n_neighbor_sites_with_t640": n_t640,
                     "n_neighbor_sites_without_t640": len(neighbor_classes) - n_t640,
                     "n_neighbor_sites_missing_method_metadata": 0,
                     "any_t640_neighbor": n_t640 > 0})

        target_key = (str(r.site), date)
        if target_key not in lookup.index:
            raise ValueError(f"target lacks method metadata: {r.site} {date}")
        target = lookup.loc[target_key]
        if pd.isna(target.truth_non_t640):
            no_non_t640_target += 1
            continue
        nb, idw = non_t640_neighbors(day, str(r.site), float(r.lat), float(r.lon), min_km, radius, k)
        if len(nb) < min_neighbors or not np.isfinite(idw):
            insufficient_non_t640_neighbors += 1
            continue
        truth_nt = float(target.truth_non_t640)
        max_nt = max(x["pm25"] for x in nb)
        nt_status = threshold_status(truth_nt, [x["pm25"] for x in nb], USG)
        high_nt = nt_status["high"]
        ceiling_nt = nt_status["ceiling"]
        hidden_nt = nt_status["hidden_extreme"]
        high_primary = bool(getattr(r, "high", False))
        ceiling_primary = bool(getattr(r, "ceiling", False))
        sensitivity.append({"target_high_primary": high_primary,
                            "target_high_non_t640": high_nt,
                            "target_ceiling_primary": ceiling_primary,
                            "target_ceiling_non_t640": ceiling_nt,
                            "target_high_status_changed": high_primary != high_nt,
                            "neighbor_ceiling_status_changed": ceiling_primary != ceiling_nt,
                            "target_hidden_non_t640": hidden_nt,
                            "idw_miss_non_t640": bool(high_nt and idw < USG),
                            "n_non_t640_neighbors": len(nb)})
    ndf = pd.DataFrame(rows)
    sdf = pd.DataFrame(sensitivity)
    summary = [{"metric": "registry target site-days", "value": len(reg)},
               {"metric": "target rows with at least one T640 neighbor", "value": int(ndf.any_t640_neighbor.sum()) if len(ndf) else 0},
               {"metric": "target rows with missing neighbor method metadata", "value": 0},
               {"metric": "targets lacking any non-T640 target reference", "value": no_non_t640_target},
               {"metric": "targets lacking enough reselected non-T640 neighbors", "value": insufficient_non_t640_neighbors},
               {"metric": "targets with non-T640 reference and enough reselected non-T640 neighbors", "value": len(sdf)},
               {"metric": "primary high-status changes under non-T640 target reference", "value": int(sdf.target_high_status_changed.sum()) if len(sdf) else 0},
               {"metric": "primary ceiling-status changes under non-T640 neighbor rebuild", "value": int(sdf.neighbor_ceiling_status_changed.sum()) if len(sdf) else 0},
               {"metric": "non-T640 hidden extremes (target high AND all reselected neighbors below 35.5)", "value": int(sdf.target_hidden_non_t640.sum()) if len(sdf) else 0},
               {"metric": "non-T640 IDW misses among non-T640 high targets", "value": int(sdf.idw_miss_non_t640.sum()) if len(sdf) else 0}]
    return ndf, pd.DataFrame(summary), sdf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aqs", nargs="+", required=True)
    ap.add_argument("--dev-rows", required=True)
    ap.add_argument("--registry")
    ap.add_argument("--out", required=True)
    ap.add_argument("--method-map", default=DEFAULT_MAP)
    ap.add_argument("--radius", type=float, default=None)
    a = ap.parse_args()

    cfg = json.load(open(os.path.join(HERE, "design_config.json")))
    radius = float(a.radius if a.radius is not None else cfg["neighbor_max_km"])
    min_km, k, min_neighbors = float(cfg["neighbor_min_km"]), int(cfg["neighbors_k"]), int(cfg["min_neighbors"])
    method_classes = load_method_classes(a.method_map)
    # Audit every retained method code in the project's 15-state source population,
    # not only target sites in the West confirmatory frame.
    pocs = pd.concat([read_poc_days(p, ALL_STATES, method_classes) for p in a.aqs], ignore_index=True)
    sd = site_day_table(pocs)
    if sd.duplicated(["site", "date"]).any():
        raise SystemExit("REFUSED: duplicate site/date after combining AQS archives; check overlapping years/files")
    print(f"{len(sd):,} site-days across the 15-state source population rebuilt from {len(a.aqs)} archive(s); EPA method map {EPA_METHODS_SNAPSHOT}")
    print(f"Method map source: {EPA_METHODS_URL}")
    # No concentrations are written. The narrow file is the legacy scorer lookup;
    # the detail file is for auditing target and neighbor composition.
    sd[["site", "date", "classes", "n_poc"]].to_csv(
        f"{a.out}_site_day_classes.csv.gz", index=False, compression="gzip")
    sd[["site", "date", "classes", "truth_class", "n_poc", "n_t640_poc", "n_non_t640_poc",
        "n_mixed_method_poc"]].to_csv(
        f"{a.out}_site_day_classes_detail.csv.gz", index=False, compression="gzip")

    # Development rows: rebuild the primary median exactly before comparing alternatives.
    dev = pd.read_csv(a.dev_rows, dtype={"site": str})
    n_col = f"n_{int(radius)}"
    if n_col not in dev:
        raise SystemExit(f"REFUSED: {a.dev_rows} has no {n_col} column; supply the matching radius rows")
    dev = dev[dev[n_col] >= min_neighbors].copy()
    dev["hidden"] = dev[f"max_{int(radius)}"] < USG
    m = dev.rename(columns={"truth": "truth_dev"}).merge(sd, on=["site", "date"], how="left")
    if m.truth.isna().any():
        raise SystemExit(f"REFUSED: {int(m.truth.isna().sum())} development rows have no rebuilt site-day; pass all "
                         "2018-2020 archives")
    gap = (m.truth - m.truth_dev).abs()
    if (gap > 1e-6).any():
        raise SystemExit(f"REFUSED: rebuilt primary median differs from radius rows on {int((gap > 1e-6).sum())} rows")
    print(f"self-check: primary median-of-POC medians matches all {len(m):,} development rows exactly")

    tabs = [class_table(m, f"development {radius:g} km: all smoke-supported USG+"),
            class_table(m[m.hidden], f"development {radius:g} km: hidden extremes")]
    pd.concat(tabs, ignore_index=True).to_csv(f"{a.out}_dev_classes.csv", index=False)

    # Collocated technology ratios: diagnostic only, not a calibration equation.
    rows = []
    for ref in ("filter", "bam", "fdms", "optical_other"):
        col = f"v_{ref}"
        if col not in m or "v_t640" not in m:
            continue
        c = m.dropna(subset=[col, "v_t640"])
        c = c[c.v_t640 > 0]
        for lo, hi, lab in ((USG, 55.5, "T640 35.5-55.4"), (55.5, 150.5, "T640 55.5-150.4"),
                            (150.5, np.inf, "T640 150.5 and above"), (USG, np.inf, "all")):
            s = c[(c.v_t640 >= lo) & (c.v_t640 < hi)]
            if not len(s):
                continue
            ratio = s[col] / s.v_t640
            rows.append({"reference_class": ref, "t640_bin": lab, "site_days": len(s), "sites": s.site.nunique(),
                         "median_ratio_reference_over_t640": ratio.median(), "q25": ratio.quantile(0.25),
                         "q75": ratio.quantile(0.75), "share_reference_below_35_5": float((s[col] < USG).mean())})
    pd.DataFrame(rows).to_csv(f"{a.out}_collocated_smoke_ratio.csv", index=False)

    # Illustrative stress scenarios only; 0.5 is not a validated correction factor.
    h = m[m.hidden].copy()
    only = h[h.truth_class == "T640-only method class"]
    mixed = h[h.truth_class == "T640 plus another method class"]
    non_t640 = h[h.truth_class == "no T640 method class (filter, BAM, FDMS or optical other)"]
    sens = [{"scenario": "primary median of POC medians", "n_targets": len(h),
             "still_at_or_above_35_5": int((h.truth >= USG).sum()), "interpretation": "primary reference"}]
    for factor in (0.75, 0.60, 0.50):
        sens.append({"scenario": f"T640-only POC-day x {factor:.2f}", "n_targets": len(only),
                     "still_at_or_above_35_5": int((only.truth * factor >= USG).sum()),
                     "interpretation": "illustrative stress factor, not a validated correction"})
    # Mixed target site-days use only non-T640 POC-days; no-T640 rows retain the primary median.
    adjusted = pd.concat([mixed.assign(adjusted=mixed.truth_non_t640),
                          non_t640.assign(adjusted=non_t640.truth)], ignore_index=True)
    sens.append({"scenario": "mixed target site-days use non-T640 POC median; no-T640 unchanged",
                 "n_targets": len(adjusted), "still_at_or_above_35_5": int((adjusted.adjusted >= USG).sum()),
                 "interpretation": "instrument-composition sensitivity, not a correction"})
    pd.DataFrame(sens).to_csv(f"{a.out}_dev_sensitivity.csv", index=False)

    # Spanish Fork case remains a development illustration, not confirmatory evidence.
    case = pocs[(pocs.site == "06-051-0001") & pocs.date.between("2018-09-01", "2018-09-30")]
    if len(case):
        cp = case.pivot_table(index="date", columns="classes", values="v", aggfunc="median").reset_index()
        cp.to_csv(f"{a.out}_case_06-051-0001.csv", index=False)

    if a.registry:
        if not np.isclose(radius, float(cfg["neighbor_max_km"])):
            raise SystemExit("REFUSED: registry audit radius must match design_config.json; rebuild registry and all dependent inputs first")
        reg = pd.read_csv(a.registry, dtype={"site": str})
        if "eligible_row" in reg:
            reg = reg[reg.eligible_row.astype(bool)].copy()
        rr = reg.merge(sd[["site", "date", "classes", "truth_class"]], on=["site", "date"], how="left")
        if rr.truth_class.isna().any():
            raise SystemExit(f"REFUSED: {int(rr.truth_class.isna().sum())} registry targets lack method metadata")
        hi = rr.high.astype(bool)
        ce = rr.ceiling.astype(bool)
        ft = pd.concat([class_table(rr[hi], "2021-2025 frame: eligible highs"),
                        class_table(rr[hi & ce], "2021-2025 frame: hidden extremes (ceiling highs)"),
                        class_table(rr[~hi], "2021-2025 frame: eligible lows")], ignore_index=True)
        ft.to_csv(f"{a.out}_frame_classes.csv", index=False)
        nd, ns, _ = _neighbor_audit(rr, sd, radius, min_km, k, min_neighbors)
        nd.to_csv(f"{a.out}_frame_neighbor_classes.csv", index=False)
        ns.to_csv(f"{a.out}_frame_non_t640_sensitivity_summary.csv", index=False)
        print("Frame target and neighbor method-class counts written; non-T640 sensitivity reselects neighbors and "
              "reports aggregates only. A corresponding AI comparison requires regenerated inputs/prompts.")


if __name__ == "__main__":
    main()
