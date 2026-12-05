"""Step 1: one PM2.5 value per monitoring site per day, 15 states. v10.

Input: EPA AirData daily_88101_<year>.csv files (unzipped), passed as arguments.
Output: site_days.csv.gz with site, state, lat, lon, date, pm25, n_pocs
(legacy n_instruments alias), and <output>_qc.csv with per-file QC counts.

QC rules:
  - keep Sample Duration "24 HOUR" (filter samplers) and "24-HR BLK AVG"
    (daily averages of continuous monitors); drop "1 HOUR" rows, which repeat
    the same instrument-day as the block average
  - drop rows whose Event Type is "Excluded" (copies with exceptional-event
    data removed); keep "None" and "Included"
  - require Observation Percent >= 75
  - v10: drop Teledyne T640/T640X method codes 236 and 238. AQS keeps both the
    original unaligned T640 data (236/238) and their corrected versions
    (736/738, retroactive Network Data Alignment) or aligned-at-collection
    data (636/638), each as its own monitor record. EPA's May 13, 2024 quick
    reference ("Quick Reference Guide to T640/T640X Data") says both versions
    stay in AQS, that users should identify them by Method Code, and that the
    aligned codes are more likely to meet bias objectives. Before v10 both
    versions voted in the site-day median. Found by the ChatGPT v9 audit.
  - v10: one value per POC-day: median within site/date/POC, then median
    across POCs. POC is an identifier for a monitor series, not a primary-monitor
    designation; POC 1 does not mean primary. The code does not claim each POC
    always represents a distinct physical instrument across time.
  - v16.1: validate every retained 88101 method code against the dated EPA map;
    unknown, missing or non-integer codes stop the build. The method-class list
    is retained as provenance; it does not alter the primary aggregation.
"""
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EPISODES = os.path.abspath(os.path.join(HERE, "..", "episodes"))
sys.path.insert(0, EPISODES)
from aqs_method_lib import EPA_METHODS_SNAPSHOT, load_method_classes, validate_method_codes  # noqa: E402

METHOD_CLASSES = load_method_classes()

EXCLUDED_METHODS = {236, 238}  # original, unaligned T640/T640X data
STATES = {
    "West": ["California", "Oregon", "Washington", "Idaho", "Montana", "Nevada",
             "Utah", "Arizona", "New Mexico", "Colorado"],
    "Southeast": ["North Carolina", "Virginia", "South Carolina", "Tennessee", "Georgia"],
}
state_region = {s: r for r, ss in STATES.items() for s in ss}
cols = ["State Code", "County Code", "Site Num", "POC", "Latitude", "Longitude",
        "Sample Duration", "Date Local", "Event Type", "Observation Percent",
        "Arithmetic Mean", "State Name", "Local Site Name", "Method Code"]

frames, qc = [], []
for path in sys.argv[1:-1]:
    d = pd.read_csv(path, usecols=cols, low_memory=False)
    d = d[d["State Name"].isin(state_region)]
    n0 = len(d)
    d = d[d["Sample Duration"].isin(["24 HOUR", "24-HR BLK AVG"])]
    d = d[d["Event Type"].fillna("None") != "Excluded"]
    d = d[d["Observation Percent"] >= 75]
    n1 = len(d)
    method = pd.to_numeric(d["Method Code"], errors="coerce")
    if method.isna().any():
        sys.exit(f"{path}: {int(method.isna().sum())} retained rows lack a numeric Method Code")
    try:
        validate_method_codes(method, METHOD_CLASSES)
    except ValueError as exc:
        sys.exit(f"{path}: {exc}")
    d["Method Code"] = method.astype(int)
    d["method_class"] = d["Method Code"].map(METHOD_CLASSES)
    d = d[~method.isin(EXCLUDED_METHODS)]
    d["site"] = (d["State Code"].astype(str).str.zfill(2) + "-" +
                 d["County Code"].astype(str).str.zfill(3) + "-" +
                 d["Site Num"].astype(str).str.zfill(4))
    poc = d.groupby(["site", "Date Local", "POC"]).agg(
        pm25=("Arithmetic Mean", "median"), rows=("Arithmetic Mean", "size"),
        versions=("Arithmetic Mean", "nunique"), method_codes=("Method Code", "nunique"),
        method_classes=("method_class", lambda x: "+".join(sorted(set(x)))), state=("State Name", "first"),
        site_name=("Local Site Name", "first"), lat=("Latitude", "first"), lon=("Longitude", "first"),
    ).reset_index()
    g = poc.groupby(["site", "Date Local"]).agg(
        pm25=("pm25", "median"),
        n_pocs=("POC", "nunique"),
        method_classes=("method_classes", lambda x: "+".join(sorted({c for v in x for c in str(v).split("+")}))),
        state=("state", "first"),
        site_name=("site_name", "first"),
        lat=("lat", "first"),
        lon=("lon", "first"),
    ).reset_index().rename(columns={"Date Local": "date"})
    g["n_instruments"] = g["n_pocs"]  # legacy alias; this is a POC count, not a verified physical-instrument count
    g["region"] = g["state"].map(state_region)
    frames.append(g)
    qc.append({"file": path.split("/")[-1], "rows_in_states": n0, "rows_after_duration_event_completeness": n1,
               "rows_dropped_t640_original_236_238": n1 - len(d),
               "poc_days_with_2plus_rows": int((poc.rows > 1).sum()),
               "poc_days_with_conflicting_values": int((poc.versions > 1).sum()),
               "poc_days_with_multiple_method_codes": int((poc.method_codes > 1).sum()),
               "method_map_snapshot": EPA_METHODS_SNAPSHOT,
               "method_codes_seen": ";".join(map(str, sorted(set(method.astype(int))))),
               "site_days": len(g)})
    print(path, len(g), "site-days;", n1 - len(d), "T640 original rows dropped")

out = pd.concat(frames, ignore_index=True)
out.to_csv(sys.argv[-1], index=False, compression="gzip")
pd.DataFrame(qc).to_csv(sys.argv[-1].replace(".csv.gz", "") + "_qc.csv", index=False)
print("total", len(out), "site-days;", out.site.nunique(), "sites")
