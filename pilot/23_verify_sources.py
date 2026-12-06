"""Step 23 (v17): verify restored raw sources against the recorded manifests and write a QC table.

Raw EPA and NOAA files stay outside the public repository. This script checks every file the
project's manifests name (raw_sources_manifest.csv: AQS daily archives and extracted CSVs;
comparator_sources_manifest.csv: HMS smoke zips, ISD-Lite weather files, isd-history.csv and the
v10 site-day table) against its recorded SHA-256, optionally downloads a missing file from its
official URL, and summarizes each AQS year (rows, sites, POCs, dates, method codes, events).

Usage:
  python 23_verify_sources.py --data-dir ../../source_data [--download-missing] \
      [--out source_restoration_manifest.csv] [--qc source_qc_aqs.csv]
--data-dir is searched recursively by file name. Exit status 1 if any file is missing or differs.
"""
import argparse
import csv
import hashlib
import os
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
AQS_URL = "https://aqs.epa.gov/aqsweb/airdata/{f}"
HMS_URL = "https://satepsanone.nesdis.noaa.gov/pub/FIRE/web/HMS/Smoke_Polygons/Shapefile/{y}/{m}/{f}"
ISD_URL = "https://noaa-isd-pds.s3.amazonaws.com/isd-lite/data/{y}/{f}"
HIST_URL = "https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def official_url(name):
    """Official download URL for a manifest file name, or '' for derived files."""
    if name.startswith("daily_88101_") and name.endswith(".zip"):
        return AQS_URL.format(f=name)
    if name.startswith("hms_smoke"):
        d = name[len("hms_smoke"):len("hms_smoke") + 8]
        return HMS_URL.format(y=d[:4], m=d[4:6], f=name)
    if name.startswith("isdlite_"):
        base = name[len("isdlite_"):]
        return ISD_URL.format(y=base[-7:-3], f=base)
    if name == "isd-history.csv":
        return HIST_URL
    return ""


def manifest_rows():
    rows = []
    for fn, col_file, col_sha in (("raw_sources_manifest.csv", None, None),
                                  ("comparator_sources_manifest.csv", "file", "sha256")):
        p = os.path.join(HERE, fn)
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                name = r.get(col_file) if col_file else (r.get("file") or r.get("name") or r.get("path"))
                sha = r.get(col_sha) if col_sha else (r.get("sha256") or r.get("zip_sha256"))
                if name:
                    rows.append({"manifest": fn, "file": os.path.basename(name), "recorded_sha256": sha})
                    if not col_file and r.get("csv_sha256"):
                        rows.append({"manifest": fn, "file": os.path.basename(name).replace(".zip", ".csv"),
                                     "recorded_sha256": r["csv_sha256"]})
    return rows


def aqs_qc(path):
    import pandas as pd
    cols = ["State Code", "County Code", "Site Num", "POC", "Date Local", "Sample Duration", "Event Type",
            "Arithmetic Mean", "Method Code"]
    d = pd.read_csv(path, usecols=cols, low_memory=False,
                    dtype={"State Code": str, "County Code": str, "Site Num": str})
    site = d["State Code"] + "-" + d["County Code"] + "-" + d["Site Num"]
    return {"file": os.path.basename(path), "rows": len(d), "sites": site.nunique(),
            "site_pocs": (site + ":" + d.POC.astype(str)).nunique(),
            "date_min": d["Date Local"].min(), "date_max": d["Date Local"].max(),
            "method_codes": d["Method Code"].nunique(),
            "rows_t640_original_236_238": int(d["Method Code"].isin([236, 238]).sum()),
            "rows_t640_aligned_636_638_736_738": int(d["Method Code"].isin([636, 638, 736, 738]).sum()),
            "missing_mean": int(d["Arithmetic Mean"].isna().sum()),
            "negative_mean": int((d["Arithmetic Mean"] < 0).sum()),
            "event_types": ";".join(f"{k}={v}" for k, v in d["Event Type"].value_counts().items()),
            "sample_durations": ";".join(f"{k}={v}" for k, v in d["Sample Duration"].value_counts().items())}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--download-missing", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "source_restoration_manifest.csv"))
    ap.add_argument("--qc", default=os.path.join(HERE, "source_qc_aqs.csv"))
    a = ap.parse_args()
    index = {}
    for root, _, files in os.walk(a.data_dir):
        for f in files:
            index.setdefault(f, os.path.join(root, f))
    out, bad = [], 0
    for r in manifest_rows():
        p = index.get(r["file"])
        url = official_url(r["file"])
        if p is None and a.download_missing and url:
            p = os.path.join(a.data_dir, "downloaded", r["file"])
            os.makedirs(os.path.dirname(p), exist_ok=True)
            urllib.request.urlretrieve(url, p)
        got = sha256(p) if p else ""
        status = "missing" if not p else ("match" if got == r["recorded_sha256"] else "MISMATCH")
        if r["file"].endswith(".zip") and p and status == "match" and r["file"].startswith(("daily", "hms")):
            with zipfile.ZipFile(p) as z:
                if z.testzip() is not None:
                    status = "CORRUPT_ZIP"
        bad += status != "match"
        out.append(dict(r, sha256=got, status=status, bytes=os.path.getsize(p) if p else "", official_url=url))
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    counts = {}
    for r in out:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(f"{len(out)} manifest files checked: {counts} -> {a.out}")
    qc = [aqs_qc(index[f]) for f in sorted(index) if f.startswith("daily_88101_") and f.endswith(".csv")]
    if qc:
        with open(a.qc, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(qc[0]))
            w.writeheader()
            w.writerows(qc)
        print(f"AQS QC for {len(qc)} yearly files -> {a.qc}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
