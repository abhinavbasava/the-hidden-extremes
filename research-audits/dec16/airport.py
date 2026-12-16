"""Public weather only. Daily FU reports are supporting evidence, not fire attribution."""
import csv,urllib.parse,urllib.request,datetime as dt,json,io,hashlib,sys,re,time,collections,pathlib
states={'California':'SFO SAC FAT RDD LAX ONT','Oregon':'MFR PDX EUG RDM','Idaho':'BOI PIH LWS COE','Montana':'MSO BIL GTF HLN','Washington':'SEA GEG YKM ALW','Utah':'SLC SGU OGD','Colorado':'DEN GJT COS','New Mexico':'ABQ SAF FMN','Nevada':'RNO LAS EKO'}
airport={a:s for s,stations in states.items() for a in stations.split()}
def offset(a):return 8 if airport[a] in ['California','Oregon','Washington','Nevada'] or a in ['LWS','COE'] else 7
def days(a,b):
 while a<=b:yield a;a+=dt.timedelta(days=1)
def requested(roster):
 need=collections.defaultdict(set)
 for r in csv.DictReader(open(roster)):
  if r['region']!='West':continue
  for d in days(*[dt.date.fromisoformat(r[k]) for k in ('start','end')]):
   for s in r['states'].split(', '):need[d].update(states[s].split())
 return need
def parse(data,need):
 rows=collections.defaultdict(collections.Counter)
 reader=csv.DictReader(io.StringIO(data))
 assert {'station','valid','wxcodes'}.issubset(reader.fieldnames or [])
 for r in reader:
  a=r['station'];d=(dt.datetime.fromisoformat(r['valid'])-dt.timedelta(hours=offset(a))).date()
  if a not in need.get(d,()):continue
  codes=re.findall('[A-Z]+',r['wxcodes'])
  row=rows[d,a];row['reports']+=1
  for c in ('FU','HZ','DU','SA','BLDU','DS','BLSA'):
   if c in codes:row[c]+=1
 return rows
def run():
 need=requested('episodes/review_packet/reduced_disclosure_v2/primary_reviewer_A.csv')
 output=pathlib.Path('airport-results');output.mkdir(exist_ok=True)
 journal=[];allrows={}
 for yr,mo in sorted({(d.year,d.month) for d in need}):
  if '--retry-six' in sys.argv and (yr,mo) not in {(2021,7),(2023,5),(2023,9),(2024,7),(2025,6),(2025,8)}:continue
  dates=[d for d in need if (d.year,d.month)==(yr,mo)]
  start=min(dates);end=max(dates)+dt.timedelta(days=2)
  stations=sorted(set.union(*(need[d] for d in dates)))
  q=dict(station=stations,data='wxcodes',year1=start.year,month1=start.month,day1=start.day,year2=end.year,month2=end.month,day2=end.day,tz='Etc/UTC',format='onlycomma',latlon='no',elev='no',missing='M',trace='T',direct='no',report_type=[3,4])
  url='https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?'+urllib.parse.urlencode(q,doseq=True)
  entry={'url':url,'month':str(start)[:7],'retrieved_utc':dt.datetime.now(dt.timezone.utc).isoformat()}
  try:
   with urllib.request.urlopen(url,timeout=75) as reply: raw=reply.read(16000001)
   assert len(raw)<16000001
   entry['sha256']=hashlib.sha256(raw).hexdigest()
   rows=parse(raw.decode('utf-8-sig'),need)
   assert rows
   allrows.update({k:v for k,v in rows.items() if k[0] in dates})
   entry['status']='ok'
  except Exception as exc:entry['status']='error '+repr(exc)[:170]
  journal.append(entry);print(entry['month'],entry['status'],flush=True)
  if len(journal)>=3 and all(i['status']!='ok' for i in journal[-3:]):break
  time.sleep(11)
 (output/'sources.json').write_text(json.dumps(journal,indent=2))
 cols='reports FU HZ DU SA BLDU DS BLSA'.split()
 with (output/'airport_daily.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['date','station','state']+cols)
  for d in sorted(need):
   for a in sorted(need[d]):
    r=allrows.get((d,a));w.writerow([d,a,airport[a]]+([r[c] for c in cols] if r else ['']*len(cols)))
 if any(e['status']!='ok' for e in journal):raise SystemExit('Partial retrieval, missing days unknown.')
if __name__=='__main__':
 if '--test' in sys.argv:
  d=dt.date(2021,8,1);v=parse('station,valid,wxcodes\nSFO,2021-08-02 07:05,FU\nSFO,2021-08-02 08:05,HZ\nBOI,2021-08-01 08:05,BLDU\n',{d:{'SFO','BOI'}})
  assert v[d,'SFO']['FU']==1 and v[d,'SFO']['HZ']==0 and v[d,'BOI']['BLDU']==1 and v[d,'BOI']['DU']==0
  print(len(requested('episodes/review_packet/reduced_disclosure_v2/primary_reviewer_A.csv')))
 else:run()
