"""Verify pinned AQS archive and member bytes BEFORE analysis. Aggregate QC only.
Run on a private cache. Never adopt changed upstream files as pinned originals.
python episodes/verify_aqs_archives.py --cache /path/to/cache --out /path/to/report.json [--download-missing]
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://aqs.epa.gov/aqsweb/airdata/"
LIMIT = 150 * 1024**2
MEMBER_LIMIT = 1024**3

def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def manifest():
    result = {}
    for p in (ROOT/"pilot/raw_sources_manifest.csv", ROOT/"episodes/raw_sources_manifest_2021_2025.csv"):
        with p.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                name, h = r["file"], r["sha256"]
                if name in result or not re.fullmatch(r"[0-9a-f]{64}",h):
                    raise ValueError("duplicate file or invalid digest in manifest")
                result[name] = h
    expected = {f"daily_88101_{y}.{ext}" for y in range(2018,2026) for ext in ("zip","csv")}
    if set(result) != expected:
        raise ValueError("wrong manifest membership")
    return result

def copy_bounded(src, dest, limit):
    n = 0
    while chunk := src.read(1024*1024):
        n += len(chunk)
        if n > limit:
            raise ValueError("size limit exceeded")
        dest.write(chunk)

def fetch_archive(dest, expected, download):
    if dest.exists():
        if not dest.is_file() or dest.is_symlink():
            raise ValueError("cache entry must be a regular local file")
        if digest(dest) != expected:
            raise ValueError("local archive hash mismatch; preserve original")
        return
    if not download:
        raise FileNotFoundError(dest.name)
    with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
        tmp=Path(f.name)
    try:
        with urllib.request.urlopen(BASE+dest.name,timeout=60) as src, tmp.open("wb") as f:
            copy_bounded(src,f,LIMIT)
        if digest(tmp) != expected:
            raise ValueError("download differs from pinned archive; no automatic adoption")
        os.replace(tmp,dest)
    finally:
        tmp.unlink(missing_ok=True)

def extract_verified(archive, dest, expected):
    if dest.exists() and (not dest.is_file() or dest.is_symlink() or digest(dest)!=expected):
        raise ValueError("existing extracted CSV differs from pin")
    with zipfile.ZipFile(archive) as z:
        entries=[i for i in z.infolist() if i.filename==dest.name]
        if len(entries)!=1 or entries[0].is_dir() or entries[0].file_size>MEMBER_LIMIT:
            raise ValueError("expected single bounded archive member")
        with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
            tmp=Path(f.name)
        try:
            with z.open(entries[0]) as src, tmp.open("wb") as f:
                copy_bounded(src,f,MEMBER_LIMIT)
            if digest(tmp)!=expected:
                raise ValueError("extracted member hash mismatch")
            if not dest.exists():
                os.replace(tmp,dest)
        finally:
            tmp.unlink(missing_ok=True)

def qc(path,year):
    import numpy as np
    import pandas as pd
    from aqs_method_lib import load_method_classes, validate_method_codes
    from reference_lib import ALL_STATES
    columns=["Parameter Code","Units of Measure","Date Local","State Name","Sample Duration",
             "Event Type","Observation Percent","Arithmetic Mean","Method Code",
             "State Code","County Code","Site Num","POC","Latitude","Longitude"]
    totals=dict(national_rows=0,project_rows=0,screened_rows=0,removed_unaligned=0,
                retained_rows=0,retained_negative=0,missing_event_type=0)
    codes=set()
    for d in pd.read_csv(path,usecols=columns,chunksize=100000,low_memory=False,keep_default_na=False):
        totals["national_rows"]+=len(d)
        dates=pd.to_datetime(d["Date Local"],format="%Y-%m-%d",errors="coerce")
        if not dates.dt.year.eq(year).all() or not pd.to_numeric(d["Parameter Code"],errors="coerce").eq(88101).all():
            raise ValueError("wrong parameter or year")
        if not d["Units of Measure"].eq("Micrograms/cubic meter (LC)").all():
            raise ValueError("unexpected concentration unit")
        p=d[d["State Name"].isin(ALL_STATES)].copy()
        totals["project_rows"]+=len(p)
        p=p[p["Sample Duration"].isin(["24 HOUR","24-HR BLK AVG"])]
        if not p["Event Type"].isin(["None","Included","Excluded",""]).all():
            raise ValueError("unknown event category")
        totals["missing_event_type"]+=int(p["Event Type"].eq("").sum())
        obs=pd.to_numeric(p["Observation Percent"],errors="coerce")
        p=p[p["Event Type"].ne("Excluded") & obs.ge(75)].copy()
        totals["screened_rows"]+=len(p)
        methods=pd.to_numeric(p["Method Code"],errors="coerce")
        validate_method_codes(methods,load_method_classes())
        codes.update(methods.astype(int).tolist())
        original=methods.isin([236,238])
        totals["removed_unaligned"]+=int(original.sum())
        p=p[~original]
        v=pd.to_numeric(p["Arithmetic Mean"],errors="coerce")
        lat=pd.to_numeric(p["Latitude"],errors="coerce")
        lon=pd.to_numeric(p["Longitude"],errors="coerce")
        poc=pd.to_numeric(p["POC"],errors="coerce")
        if not np.isfinite(v).all() or not lat.between(-90,90).all() or not lon.between(-180,180).all() or not (poc.between(1,99)&poc.mod(1).eq(0)).all():
            raise ValueError("invalid retained measurement, coordinates or POC")
        totals["retained_rows"]+=len(p)
        totals["retained_negative"]+=int(v.lt(0).sum()) # reported, not silently clipped
    if not totals["retained_rows"]:
        raise ValueError("empty retained project data")
    return dict(totals,method_codes=sorted(codes))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--download-missing",action="store_true")
    a=p.parse_args()
    a.cache.mkdir(parents=True,exist_ok=True)
    expected=manifest()
    rows=[]
    for year in range(2018,2026):
        archive=a.cache/f"daily_88101_{year}.zip"
        member=archive.with_suffix(".csv")
        row={"year":year,"archive":archive.name,"period":"development" if year<=2020 else "evaluation"}
        try:
            fetch_archive(archive,expected[archive.name],a.download_missing)
            row["archive_sha256"]=digest(archive)
            extract_verified(archive,member,expected[member.name])
            row["member_sha256"]=digest(member)
            row["qc"]=qc(member,year)
            row["status"]="pass"
        except Exception as e:
            row["status"]="fail"
            row["error"]=f"{type(e).__name__}: {e}"
        rows.append(row)
        print(year,row["status"],row.get("error",""),flush=True)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps({"schema":1,"rows":rows,"all_pass":all(r["status"]=="pass" for r in rows)},indent=2)+"\n")
    return 0 if all(r["status"]=="pass" for r in rows) else 1

if __name__=="__main__":
    raise SystemExit(main())
