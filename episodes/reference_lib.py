"""Shared EPA 88101 POC/site-day aggregation and spatial sensitivity helpers."""
from __future__ import annotations

import numpy as np
import pandas as pd

from aqs_method_lib import classify_method_code, load_method_classes, load_method_types, validate_method_codes

WEST = ["California", "Oregon", "Washington", "Idaho", "Montana", "Nevada", "Utah", "Arizona", "New Mexico", "Colorado"]
SOUTHEAST = ["North Carolina", "Virginia", "South Carolina", "Tennessee", "Georgia"]
ALL_STATES = WEST + SOUTHEAST
AQS_COLS = ["State Code", "County Code", "Site Num", "POC", "Latitude", "Longitude", "Sample Duration",
            "Date Local", "Event Type", "Observation Percent", "Arithmetic Mean", "State Name", "Local Site Name",
            "Method Code", "Method Name"]
EXCLUDED_METHODS = {236, 238}


def site_id_frame(d: pd.DataFrame) -> pd.Series:
    return (d["State Code"].astype(str).str.zfill(2) + "-" + d["County Code"].astype(str).str.zfill(3) + "-" +
            d["Site Num"].astype(str).str.zfill(4))


def read_poc_days(path: str, states=WEST, method_classes=None, method_map_path=None) -> pd.DataFrame:
    """One median per site/date/POC; retain EPA class and method-type metadata for each POC-day."""
    mapping = method_classes if method_classes is not None else (load_method_classes(method_map_path) if method_map_path else load_method_classes())
    method_types = load_method_types(method_map_path) if method_map_path else load_method_types()
    d = pd.read_csv(path, usecols=AQS_COLS, low_memory=False)
    d = d[d["State Name"].isin(states)].copy()
    d = d[d["Sample Duration"].isin(["24 HOUR", "24-HR BLK AVG"])]
    d = d[d["Event Type"].fillna("None") != "Excluded"]
    d = d[d["Observation Percent"] >= 75]
    method = pd.to_numeric(d["Method Code"], errors="coerce")
    if method.isna().any():
        raise ValueError(f"{path}: {int(method.isna().sum())} retained rows have missing/non-numeric Method Code")
    validate_method_codes(method, mapping)
    d["method_code_int"] = method.astype(int)
    d = d[~d.method_code_int.isin(EXCLUDED_METHODS)].copy()
    d["instrument_class"] = d.method_code_int.map(mapping)
    d["epa_method_type"] = d.method_code_int.map(method_types)
    if d.epa_method_type.isna().any():
        raise ValueError(f"{path}: missing EPA method type in the dated method map")
    d["has_t640"] = d.instrument_class.eq("t640")
    d["site"] = site_id_frame(d)
    rows = []
    for (site, date, poc), g in d.groupby(["site", "Date Local", "POC"], sort=False):
        classes = sorted(set(g.instrument_class))
        types = sorted(set(g.epa_method_type))
        codes = sorted(set(g.method_code_int.astype(int)))
        rows.append({"site": site, "date": str(date), "POC": poc,
                     "v": float(g["Arithmetic Mean"].median()), "method_types": "+".join(types), "state": g["State Name"].iloc[0],
                     "site_name": g["Local Site Name"].iloc[0], "lat": float(g["Latitude"].iloc[0]),
                     "lon": float(g["Longitude"].iloc[0]), "classes": "+".join(classes),
                     "method_codes": "+".join(map(str, codes)), "has_t640": bool(g.has_t640.any()),
                     "mixed_method_classes": len(classes) > 1, "n_rows": len(g)})
    return pd.DataFrame(rows)


def truth_class(classes: str) -> str:
    s = set(str(classes).split("+")) if classes else set()
    if s == {"t640"}:
        return "T640-only method class"
    if "t640" in s:
        return "T640 plus another method class"
    return "no T640 method class (filter, BAM, FDMS or optical other)"


def threshold_status(target_value: float, neighbor_values, threshold: float = 35.5) -> dict:
    """Separate target-high status, neighbor ceiling, and their conjunction (hidden extreme)."""
    values = np.asarray(list(neighbor_values), dtype=float)
    if values.size == 0 or not np.isfinite(values).all() or not np.isfinite(float(target_value)):
        raise ValueError("threshold status requires a finite target and at least one finite neighbor")
    high = bool(float(target_value) >= threshold)
    ceiling = bool(float(values.max()) < threshold)
    return {"high": high, "ceiling": ceiling, "hidden_extreme": bool(high and ceiling)}


def site_day_table(pocs: pd.DataFrame) -> pd.DataFrame:
    """Build primary median-of-POC medians and instrument sensitivity alternatives."""
    rows = []
    for (site, date), g in pocs.groupby(["site", "date"], sort=False):
        all_classes = sorted({c for val in g.classes for c in str(val).split("+") if c})
        non = g[~g.has_t640]
        t640 = g[g.has_t640]
        row = {"site": site, "date": date, "truth": float(g.v.median()),
               "truth_max_poc": float(g.v.max()),
               "truth_non_t640": float(non.v.median()) if len(non) else np.nan,
               "truth_t640_poc_median": float(t640.v.median()) if len(t640) else np.nan,
               "n_poc": int(g.POC.nunique()), "n_t640_poc": int(g.loc[g.has_t640, "POC"].nunique()),
               "n_non_t640_poc": int(g.loc[~g.has_t640, "POC"].nunique()),
               "n_mixed_method_poc": int(g.mixed_method_classes.sum()),
               "classes": "+".join(all_classes), "truth_class": truth_class("+".join(all_classes)),
               "lat": float(g.lat.iloc[0]), "lon": float(g.lon.iloc[0]), "state": g.state.iloc[0]}
        for cls in ("filter", "bam", "fdms", "optical_other", "t640"):
            s = g[g.classes.map(lambda x: cls in str(x).split("+"))]
            row[f"v_{cls}"] = float(s.v.median()) if len(s) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def haversine_km(lat1, lon1, lat2, lon2):
    p = np.pi / 180
    a = (np.sin((lat2 - lat1) * p / 2) ** 2 +
         np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2)
    return 12742 * np.arcsin(np.sqrt(a))


def non_t640_neighbors(day: pd.DataFrame, target_site: str, lat: float, lon: float,
                       min_km: float, max_km: float, k: int):
    """Re-select nearest sites after excluding any POC-day containing a T640 stream.

    Mirrors context_lib.neighbors: raw-distance eligibility and nearest-k selection,
    then 0.1-km distance and 0.01-ug/m3 value rounding for IDW weights.
    """
    d = day[(day.site != target_site) & day.truth_non_t640.notna()].copy()
    if d.empty:
        return [], np.nan
    d["dist_raw"] = haversine_km(lat, lon, d.lat.to_numpy(), d.lon.to_numpy())
    d = d[(d.dist_raw >= min_km) & (d.dist_raw <= max_km)].nsmallest(k, "dist_raw").copy()
    if d.empty:
        return [], np.nan
    d["dist"] = d.dist_raw.round(1)
    d["pm25"] = d.truth_non_t640.round(2)
    weights = 1 / np.square(d.dist.to_numpy())
    idw = float(np.sum(d.pm25.to_numpy() * weights) / weights.sum())
    return d[["site", "dist", "pm25", "truth_class"]].to_dict("records"), idw
