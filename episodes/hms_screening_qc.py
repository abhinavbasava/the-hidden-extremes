"""Aggregate HMS screen diagnostic. Does not change candidate decisions or expose individual rows."""
import argparse
import json
from pathlib import Path
import pandas as pd


def summarize(d):
    needed = {"date", "hms_density", "hms_note"}
    if needed - set(d):
        raise ValueError("missing HMS overlay columns")
    date = pd.to_datetime(d.date, format="%Y-%m-%d", errors="coerce")
    dens = pd.to_numeric(d.hms_density, errors="coerce")
    if date.isna().any() or not dens.isin([-1, 0, 1, 2, 3]).all():
        raise ValueError("invalid date or density code")
    note = d.hms_note.fillna("").astype(str).str.strip().str.lower()
    error = note.str.startswith(("download failed:", "read failed:")) | dens.eq(-1)
    unknown_density = note.eq("plume without density field") & ~error
    other = note.ne("") & ~error & ~unknown_density
    known = ~(error | unknown_density | other)
    result = []
    for year in sorted(date.dt.year.unique()):
        mask = date.dt.year.eq(year)
        result.append({"year": int(year), "high_site_days": int(mask.sum()),
                       "dates": int(date[mask].nunique()),
                       "unknown_archive_rows": int((mask & error).sum()),
                       "unknown_archive_dates": int(date[mask & error].nunique()),
                       "unknown_density_rows": int((mask & unknown_density).sum()),
                       "other_note_rows": int((mask & other).sum()),
                       "observed_no_polygon_rows": int((mask & known & dens.eq(0)).sum()),
                       "observed_light_rows": int((mask & known & dens.eq(1)).sum()),
                       "observed_medium_heavy_rows": int((mask & known & dens.ge(2)).sum())})
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("overlay", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    result = summarize(pd.read_csv(a.overlay, usecols=["date", "hms_density", "hms_note"]))
    if not result:
        raise SystemExit("empty HMS overlay")
    uncertain = sum(r["unknown_archive_rows"] + r["unknown_density_rows"] + r["other_note_rows"] for r in result)
    a.out.write_text(json.dumps({"rows": result, "uncertain_rows": uncertain, "interpretation": "no polygon is not proof of no surface smoke"}, indent=2) + "\n")
    print(f"HMS diagnostic: {uncertain} rows need source/metadata review; no decisions changed")
    return 1 if uncertain else 0


if __name__ == "__main__":
    raise SystemExit(main())
