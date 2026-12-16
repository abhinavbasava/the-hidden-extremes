"""Run with /usr/bin/python3 hms_check.py PROJECT_DIR EXTRACTED_SNAPSHOT_DIR. Only aggregate QC leaves this script."""
import sys,datetime as dt,csv,hashlib,gzip,collections,pathlib,json
from osgeo import ogr,gdal
ogr.UseExceptions()
root,snap=map(pathlib.Path,sys.argv[1:]); out=pathlib.Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pins=json.loads((out/'annual_hms_schema_audit.json').read_text())['rows']
high=root/'episodes/high_with_hms.csv.gz'
assert hashlib.sha1(b'blob '+str(high.stat().st_size).encode()+b'\0'+high.read_bytes()).hexdigest()=='d5a5de5359fd4063161fd7905958eea86bbaf5af'
byday=collections.defaultdict(list)
with gzip.open(high,'rt') as f:
 for r in csv.DictReader(f):
  assert not r['hms_note']
  pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint_2D(float(r['lon']),float(r['lat']))
  byday[dt.date.fromisoformat(r['date'])].append((pt,int(r['hms_density']),r['region'],collections.defaultdict(int)))
assert sum(map(len,byday.values()))==4107
variants=['startUTC','endUTC','spanUTC','spanUTCminus7','spanUTCminus8','spanUTC_skip_invalid','spanUTC_repaired']
records=0; invalid=0;invalid_pairs=0
gdal.PushErrorHandler('CPLQuietErrorHandler')
for pin in pins:
 p=snap/('hms_smoke%d.zip'%pin['year']);assert digest(p)==pin['sha256']
 ds=ogr.Open('/vsizip/'+str(p.resolve()));ly=ds.GetLayer(0)
 assert ly.GetFeatureCount()==pin['features'] and ly.GetSpatialRef().GetAuthorityCode(None)=='4326'
 for r in ly:
  records+=1
  s,e=[dt.datetime.strptime(r[k],'%Y%j %H%M') for k in ('Start','End')]
  assert s<=e
  rank={'Light':1,'Medium':2,'Heavy':3}[r['Density'].strip().title()]
  g=r.GetGeometryRef();valid=g.IsValid();invalid+=int(not valid)
  fix=g if valid else g.MakeValid()
  x0,x1,y0,y1=g.GetEnvelope()
  dates=collections.defaultdict(set)
  dates[s.date()].add('startUTC');dates[e.date()].add('endUTC')
  for shift,tag in [(0,'spanUTC'),(7,'spanUTCminus7'),(8,'spanUTCminus8')]:
   a,b=[(v-dt.timedelta(hours=shift)).date() for v in [s,e]]
   for j in range((b-a).days+1):dates[a+dt.timedelta(days=j)].add(tag)
  for d,keys in dates.items():
   for pt,old,region,scores in byday.get(d,()):
    if not (x0<=pt.GetX()<=x1 and y0<=pt.GetY()<=y1):continue
    if not valid:invalid_pairs+=1
    raw=g.Contains(pt)
    if raw:
     for k in keys:scores[k]=max(scores[k],rank)
    if 'spanUTC' in keys:
     if valid and raw:scores['spanUTC_skip_invalid']=max(scores['spanUTC_skip_invalid'],rank)
     if (raw if valid else fix.Contains(pt)):scores['spanUTC_repaired']=max(scores['spanUTC_repaired'],rank)
 print(pin['year'],records,invalid,flush=True)
gdal.PopErrorHandler()
assert records==106169 and invalid==18
print('Invalid polygon bbox by site-day pairs across tested dates',invalid_pairs)
with (out/'smoke_agreement.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['region','year','assignment','rows','original_screen','alternate_screen','density_mismatch','lost_screen','gained_screen','changed_vs_utc_span','screen_change_vs_utc_span'])
 for reg in ['All','West','Southeast']:
  for yr in ['All',2021,2022,2023,2024,2025]:
   for k in variants:
    vals=[(a,b[k],b['spanUTC']) for d,v in byday.items() if yr=='All' or d.year==yr for _,a,r,b in v if reg=='All' or r==reg]
    row=[reg,yr,k,len(vals)]+[sum(test(a,b,c) for a,b,c in vals) for test in [lambda a,b,c:a>=2,lambda a,b,c:b>=2,lambda a,b,c:a!=b,lambda a,b,c:a>=2>b,lambda a,b,c:a<2<=b,lambda a,b,c:b!=c,lambda a,b,c:(b>=2)!=(c>=2)]]
    assert row[4]-row[7]+row[8]==row[5]
    w.writerow(row)
    if yr==reg=='All':print(row)
