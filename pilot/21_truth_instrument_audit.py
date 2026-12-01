"""Step 21 (v15): which instrument made each "truth" value, and how much does that matter in smoke?

Why: the v15 check of the strongest development case (Mammoth Lakes, 06-051-0001, Oct 23, 2020: 295.2
µg/m³ with every neighbor below 25) found that its only reading that day came from a Teledyne T640X
(method 738, corrected), and that the site's collocated filter FRM (method 145) read about half of the
T640X on every smoky sampling day that autumn (Sep 6 to Oct 24, 2020). EPA's laboratory work found
"large positive and negative" T640 artifacts in biomass smoke (Long et al. 2023, J. Air Waste Manag.
Assoc., PMC10112149), and a national FRM/FEM comparison found light-scattering FEMs read 28% above
collocated FRMs on average (Khan et al. 2024, Atmosphere). Filters are not perfect in smoke either:
semi-volatile organics can evaporate from FRM filters (Holder et al. 2020, Sensors, PMC7506753).
So a hidden extreme can partly be an instrument effect. This script measures how much of the
development set and of the 2021-2025 automated frame rests on a T640 alone.

The site-day value is rebuilt with the same rules as episodes/01_site_days.py (24-hour rows,
Event Type not "Excluded", Observation Percent >= 75, T640 originals 236/238 dropped, median within a
POC-day, then median across POCs), so the script can check itself against the radius rows.

Instrument classes (from the AQS Method Name):
  t640    : "Teledyne T640" (corrected or aligned codes 736/738/636/638)
  filter  : gravimetric filter samplers (FRM), excluding continuous FDMS/TEOM monitors
  bam     : beta attenuation monitors (BAM-1020, BAM-1022, Thermo 5014i/5030, Teledyne 602)
  other   : any other continuous monitor (FDMS TEOM, GRIMM, ...)

Usage:
  python pilot/21_truth_instrument_audit.py --aqs <daily_88101_YYYY.csv ...> \
      --dev-rows pilot/radius_rows_smoke_usg.csv [--registry PRIVATE_registry.csv.gz] --out pilot/truth_instrument
Writes only aggregate tables (no withheld value is printed for the 2021-2025 frame):
  <out>_site_day_classes.csv.gz (site, date, instrument classes; no values: the input to
  10_score.py --truth-classes), <out>_dev_classes.csv, <out>_collocated_smoke_ratio.csv, <out>_dev_sensitivity.csv,
  <out>_frame_classes.csv (if --registry), <out>_case_06-051-0001.csv (the development case study)
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

USG = 35.5
EXCLUDED_METHODS = {236, 238}
WEST = ["California", "Oregon", "Washington", "Idaho", "Montana", "Nevada", "Utah", "Arizona", "New Mexico",
        "Colorado"]
COLS = ["State Code", "County Code", "Site Num", "POC", "Sample Duration", "Date Local", "Event Type",
        "Observation Percent", "Arithmetic Mean", "State Name", "Method Code", "Method Name"]


def instrument_class(name):
    n = str(name).lower()
    if "teledyne t640" in n:
        return "t640"
    if "beta" in n:
        return "bam"
    if "gravimetric" in n and "fdms" not in n and "teom" not in n:
        return "filter"
    return "other"


def poc_days(path, states=WEST):
    d = pd.read_csv(path, usecols=COLS, low_memory=False)
    d = d[d["State Name"].isin(states)]
    d = d[d["Sample Duration"].isin(["24 HOUR", "24-HR BLK AVG"])]
    d = d[d["Event Type"].fillna("None") != "Excluded"]
    d = d[d["Observation Percent"] >= 75]
    d = d[~pd.to_numeric(d["Method Code"], errors="coerce").isin(EXCLUDED_METHODS)]
    d["site"] = (d["State Code"].astype(str).str.zfill(2) + "-" + d["County Code"].astype(str).str.zfill(3) + "-"
                 + d["Site Num"].astype(str).str.zfill(4))
    d["cls"] = d["Method Name"].map(instrument_class)
    g = d.groupby(["site", "Date Local", "POC"]).agg(v=("Arithmetic Mean", "median"), cls=("cls", "first"),
                                                       method=("Method Code", "first")).reset_index()
    return g.rename(columns={"Date Local": "date"})


def site_day_table(pocs):
    """One row per site-day: the truth as 01_site_days.py builds it, plus per-class medians."""
    base = pocs.groupby(["site", "date"]).agg(truth=("v", "median"), n_poc=("POC", "nunique"),
                                              classes=("cls", lambda s: "+".join(sorted(set(s))))).reset_index()
    per = pocs.pivot_table(index=["site", "date"], columns="cls", values="v", aggfunc="median")
    per.columns = [f"v_{c}" for c in per.columns]
    out = base.merge(per.reset_index(), on=["site", "date"], how="left")
    non = pocs[pocs.cls != "t640"].groupby(["site", "date"]).v.median().rename("v_non_t640")
    return out.merge(non.reset_index(), on=["site", "date"], how="left")


def truth_class(classes):
    s = set(classes.split("+"))
    if s == {"t640"}:
        return "T640 only"
    if "t640" not in s:
        return "no T640 (filter, BAM or other)"
    return "T640 plus another instrument"


def class_table(df, label):
    rows = []
    for name, sub in df.groupby(df.classes.map(truth_class)):
        rows.append({"set": label, "truth_instruments": name, "site_days": len(sub),
                     "share": len(sub) / len(df) if len(df) else np.nan})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aqs", nargs="+", required=True)
    ap.add_argument("--dev-rows", required=True)
    ap.add_argument("--registry")
    ap.add_argument("--out", required=True)
    ap.add_argument("--radius", type=int, default=200)
    a = ap.parse_args()

    pocs = pd.concat([poc_days(p) for p in a.aqs], ignore_index=True)
    sd = site_day_table(pocs)
    print(f"{len(sd):,} West site-days rebuilt from {len(a.aqs)} archive(s)")
    # instrument classes only (no values): the input to 10_score.py --truth-classes
    sd[["site", "date", "classes", "n_poc"]].to_csv(f"{a.out}_site_day_classes.csv.gz", index=False,
                                                     compression="gzip")

    # ---------- development set (2018-2020 smoke-supported USG+ rows) ----------
    R = a.radius
    dev = pd.read_csv(a.dev_rows, dtype={"site": str})
    dev = dev[dev[f"n_{R}"] >= 3].copy()
    dev["hidden"] = dev[f"max_{R}"] < USG
    m = dev.rename(columns={"truth": "truth_dev"}).merge(sd, on=["site", "date"], how="left")
    if m.truth.isna().any():
        sys.exit(f"REFUSED: {int(m.truth.isna().sum())} development rows have no rebuilt site-day; pass all "
                 f"2018-2020 archives")
    gap = (m.truth - m.truth_dev).abs()
    if (gap > 1e-6).any():
        sys.exit(f"REFUSED: rebuilt truth differs from the radius rows on {int((gap > 1e-6).sum())} rows; the "
                 f"rules here no longer match 01_site_days.py")
    print(f"self-check: rebuilt truth matches all {len(m):,} development rows exactly")
    tabs = [class_table(m, f"development {R} km: all smoke-supported USG+"),
            class_table(m[m.hidden], f"development {R} km: hidden extremes")]
    dev_classes = pd.concat(tabs, ignore_index=True)
    dev_classes.to_csv(f"{a.out}_dev_classes.csv", index=False)
    print(dev_classes.to_string(index=False))

    # ---------- collocated ratio on smoke-supported USG+ days: filter (or BAM) over T640 ----------
    rows = []
    for ref in ("filter", "bam"):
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
            r = s[col] / s.v_t640
            rows.append({"reference": ref, "t640_bin": lab, "site_days": len(s), "sites": s.site.nunique(),
                         "median_ratio_ref_over_t640": r.median(), "q25": r.quantile(0.25),
                         "q75": r.quantile(0.75), "share_ref_below_35_5": float((s[col] < USG).mean())})
    coll = pd.DataFrame(rows)
    coll.to_csv(f"{a.out}_collocated_smoke_ratio.csv", index=False)
    print(coll.to_string(index=False))

    # ---------- sensitivity: how many hidden extremes survive a smaller T640 reading? ----------
    h = m[m.hidden].copy()
    sens = []
    alt = h.v_non_t640.where(h.v_non_t640.notna(), np.nan)
    sens.append({"rule": "as built (median of all instruments)", "hidden_extremes": len(h),
                 "still_at_or_above_35_5": int((h.truth >= USG).sum())})
    both = h[h.v_non_t640.notna() & h.v_t640.notna()]
    sens.append({"rule": "T640 plus another instrument: use the non-T640 reading", "hidden_extremes": len(both),
                 "still_at_or_above_35_5": int((both.v_non_t640 >= USG).sum())})
    only = h[h.classes.map(truth_class) == "T640 only"]
    for f in (0.75, 0.6, 0.5):
        sens.append({"rule": f"T640 only: reading x {f}", "hidden_extremes": len(only),
                     "still_at_or_above_35_5": int((only.truth * f >= USG).sum())})
    # whole set under the harshest rule: T640-only x 0.5, mixed -> non-T640, no-T640 unchanged
    adj = np.where(h.classes.map(truth_class) == "T640 only", h.truth * 0.5,
                   np.where(alt.notna(), alt, h.truth))
    sens.append({"rule": "all hidden extremes, harshest rule (T640 only x 0.5; mixed -> non-T640)",
                 "hidden_extremes": len(h), "still_at_or_above_35_5": int((adj >= USG).sum())})
    sens = pd.DataFrame(sens)
    sens.to_csv(f"{a.out}_dev_sensitivity.csv", index=False)
    print(sens.to_string(index=False))

    # ---------- the development case study ----------
    case = pocs[(pocs.site == "06-051-0001") & (pocs.date.between("2020-09-01", "2020-11-30"))]
    if len(case):
        cp = case.pivot_table(index="date", columns="cls", values="v", aggfunc="median").reset_index()
        if {"filter", "t640"} <= set(cp.columns):
            cp["filter_over_t640"] = cp["filter"] / cp["t640"]
        cp.to_csv(f"{a.out}_case_06-051-0001.csv", index=False)
        both = cp.dropna(subset=["filter", "t640"]) if "filter" in cp else cp.iloc[0:0]
        smoky = both[both.t640 >= 100]
        if len(smoky):
            print(f"case 06-051-0001: on {len(smoky)} sampling days with T640 >= 100, the filter FRM read "
                  f"{smoky.filter_over_t640.median():.2f} x the T640 (range {smoky.filter_over_t640.min():.2f}-"
                  f"{smoky.filter_over_t640.max():.2f})")

    # ---------- the 2021-2025 automated frame (counts only) ----------
    if a.registry:
        reg = pd.read_csv(a.registry, dtype={"site": str})
        reg = reg[reg.eligible_row.astype(bool)] if "eligible_row" in reg else reg
        rr = reg.merge(sd[["site", "date", "classes"]], on=["site", "date"], how="left")
        if rr.classes.isna().any():
            print(f"note: {int(rr.classes.isna().sum())} registry rows have no rebuilt site-day (archives missing?)")
        rr = rr.dropna(subset=["classes"])
        hi = rr.high.astype(bool)
        ce = rr.ceiling.astype(bool)
        ft = pd.concat([class_table(rr[hi], "2021-2025 frame: eligible highs"),
                        class_table(rr[hi & ce], "2021-2025 frame: hidden extremes (ceiling highs)"),
                        class_table(rr[~hi], "2021-2025 frame: eligible lows")], ignore_index=True)
        ft.to_csv(f"{a.out}_frame_classes.csv", index=False)
        print(ft.to_string(index=False))


if __name__ == "__main__":
    main()
