"""Acquire NOAA annual smoke bundles as a NEW SNAPSHOT, not historical byte parity.
Validate bounded ZIP members and inventory their layout. Never change existing pins.
No target observations or reviewer decisions are read.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone, date, timedelta

BASE="https://satepsanone.nesdis.noaa.gov/pub/FIRE/web/HMS/Smoke_Polygons/Shapefile/Annual_Bundles/"
MAX=100*1024**2
MAX_UNPACKED=500*1024**2

def sha(data): return hashlib.sha256(data).hexdigest()

def download(url):
    with urllib.request.urlopen(url,timeout=90) as r:
        data=r.read(MAX+1)
    if not data or len(data)>MAX:
        raise ValueError("empty or oversized download")
    return data

def inspect(data,year):
    dates={}
    extensions={}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries=z.infolist()
        if sum(x.file_size for x in entries)>MAX_UNPACKED:
            raise ValueError("annual uncompressed size limit exceeded")
        if len({x.filename for x in entries})!=len(entries):
            raise ValueError("duplicate member names")
        bad=z.testzip()
        if bad is not None:
            raise ValueError("CRC failed")
        for x in entries:
            if x.is_dir(): continue
            name=Path(x.filename).name
            ext=Path(name).suffix.lower()
            extensions[ext]=extensions.get(ext,0)+1
            m=re.fullmatch(r"hms_smoke(\d{8})(?:[^/]*)\.(zip|shp|shx|dbf|prj)",name,re.I)
            if m:
                day=datetime.strptime(m[1],"%Y%m%d").date()
                if day.year!=year:
                    raise ValueError("member date outside requested year")
                d=dates.setdefault(day.isoformat(),{})
                if ext in d: raise ValueError("duplicate date/extension")
                d[ext]=sha(z.read(x))
    expected={(date(year,1,1)+timedelta(days=i)).isoformat() for i in range((date(year+1,1,1)-date(year,1,1)).days)}
    complete=sum(".zip" in d or {".shp",".shx",".dbf",".prj"}<=set(d) for d in dates.values())
    return {"calendar_days":len(expected),"recognized_daily_dates":len(dates),"complete_daily_member_sets":complete,
            "member_extensions":extensions,"layout":"daily_members" if dates else "annual_or_other_layout",
            "coverage_limit":"member inventory only; does not validate daily plume geometry or surface exposure"},dates

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    a.cache.mkdir(parents=True,exist_ok=True)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    rows=[]
    all_dates={}
    for y in range(2021,2026):
        name=f"hms_smoke{y}.zip"
        row={"year":y,"url":BASE+name,"snapshot":"NEW_SNAPSHOT_NOT_ORIGINAL_PIN",
             "retrieved_utc":datetime.now(timezone.utc).isoformat()}
        try:
            dest=a.cache/name
            if dest.exists(): raise ValueError("refuse overwrite; use new snapshot directory")
            raw=download(row["url"])
            details,dates=inspect(raw,y)
            with dest.open("xb") as f: f.write(raw)
            row.update(details,sha256=sha(raw),bytes=len(raw),status="pass")
            all_dates[str(y)]=dates
        except Exception as e:
            row.update(status="fail",error=f"{type(e).__name__}: {e}")
        rows.append(row)
        print(json.dumps(row),flush=True)
    a.out.write_text(json.dumps({"rows":rows,"all_downloads_valid":all(r["status"]=="pass" for r in rows),
       "daily_member_digests":all_dates},indent=2)+"\n")
    return 0 if all(r["status"]=="pass" for r in rows) else 1

if __name__=="__main__":
    raise SystemExit(main())
