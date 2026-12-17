"""python development.py PROJECT_DIRECTORY. Analysis only. Never reads an AI scoring key or 2021–25 concentrations."""
import os
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[v]='1'
import pathlib,sys,hashlib,json
import pandas as pd,numpy as np,sklearn
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
root=pathlib.Path(sys.argv[1]).resolve()/'pilot';out=pathlib.Path(__file__).resolve().parent
pins={'pilot_inputs.csv':'7f45604096701039b66ae1e8f5b06f3ba31e72d9','comparator_training.csv':'555ca5e5659d1cd66177a89b46dc5a1497091b8b','radius_rows_smoke_usg.csv':'262afcb4eea2efc620244c310f555943718f8eb1','radius_four_way_dev_2018_2020.csv':'5fa69155c8fd1bcd15b2e6fba94e5bcb09d5460f','comparator_lib.py':'e831671a406b49e8e58f5e5777541eddb960d60e'}
for p,h in pins.items():
 b=(root/p).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h
sys.path.insert(0,str(root));import comparator_lib as lib
print('package versions',pd.__version__,np.__version__,sklearn.__version__)
T=35.5
d=pd.read_csv(root/'comparator_training.csv')
assert not d.duplicated(['site','date']).any() and set(d.year)=={2018,2019,2020}
s=d[(d.region=='West')&(d.dens>=2)].copy()
assert (s.ipw==1).all() and len(s)==9739
s['peak']=np.expm1(s.log_max_nb).round(2)
s['near_km']=np.exp(s.log_near_km).round(1)
s['high']=s.truth>=T
s['extra']=(s.idw<T)&(s.peak>=T)
assert not ((s.idw>=T)&(s.peak<T)).any()
# Complete development comparison by joining aggregate totals only. Inputs include no withheld target values.
pilot=pd.read_csv(root/'pilot_inputs.csv')
p=[json.loads(r.context_json) for r in pilot.itertuples() if r.region=='West' and json.loads(r.context_json)['hms_plume'] in ['Medium','Heavy']]
assert len(p)==31 and all(3<=len(x['neighbors'])<=5 for x in p)
assert not set(zip(d.site,d.date))&set(zip(pilot.site,pilot.date))
def indicators(nb):
 v=np.array([i['pm25'] for i in nb]);w=np.array([1/i['km']**2 for i in nb])
 return np.average(v,weights=w)>=T,max(v)>=T
flags=np.array([indicators(x['neighbors']) for x in p])
r=pd.read_csv(root/'radius_rows_smoke_usg.csv');r=r[r.n_150>=3]
assert len(r)==2358 and (r.truth>=T).all()
a=pd.read_csv(root/'radius_four_way_dev_2018_2020.csv');a=a[(a.radius_km==150)&(a['set']=='all eligible')].iloc[0]
assert len(r)==a.smoke_usg_site_days
rows=[];hi=len(r);lo=len(s)+len(p)-hi
for i,(name,key,col) in enumerate([('IDW','idw','idw_150'),('Any high neighbor','peak','max_150')]):
 tp=int((r[col]>=T).sum());fp=int((s[key]>=T).sum()+flags[:,i].sum()-tp)
 assert 0<=fp<=lo
 if i==0:assert np.isclose(fp/lo,a.idw_false_alarm_smoke_below) and np.isclose(1-tp/hi,a.idw_miss_smoke_usg)
 else:assert np.isclose(1-tp/hi,a.ceiling_share_of_smoke_usg)
 rows.append(dict(method=name,highs=hi,lows=lo,correct_flags=tp,misses=hi-tp,false_flags=fp,correct_quiet=lo-fp,miss_rate=(hi-tp)/hi,false_alarm_rate=fp/lo,precision=tp/(tp+fp)))
print(pd.DataFrame(rows).to_string(index=False))
pd.DataFrame(rows).to_csv(out/'all_development_counts.csv',index=False)
# Forward time predictions. No feature tuning on the later year.
base=['log_idw','log_max_nb','log_near_km']
smoke=base+['plume_medium','plume_heavy','plume_light','plume_unavailable','month_sin','month_cos','west']
preds=[]
for yr in [2019,2020]:
 train=d[d.year<yr];test=s[s.year==yr].copy()
 assert train.date.max()<test.date.min()
 test['trained_through']=yr-1
 for name,cols in [('trees_neighbors',base),('trees_smoke_calendar_region',smoke),('trees_all',lib.FEATURES)]:
  m=HGB(max_iter=100,max_leaf_nodes=15,min_samples_leaf=30,l2_regularization=1,learning_rate=.06,early_stopping=False,random_state=2026)
  m.fit(train[cols],train.truth,sample_weight=train.ipw)
  test[name]=np.maximum(0,m.predict(test[cols]))
 test['regression']=lib.predict(lib.fit(train,'unweighted'),test,'smearing')
 preds.append(test)
o=pd.concat(preds).sort_values(['date','site']).reset_index(drop=True)
methods=['idw','peak','regression','trees_neighbors','trees_smoke_calendar_region','trees_all']
assert np.isfinite(o[methods]).all().all() and not o.duplicated(['site','date']).any()
o['site_code']=o.site.map(lambda x:hashlib.sha256(str(x).encode()).hexdigest()[:12])
o['status']='development_only'
o[['status','site_code','date','trained_through','dens','near_km','truth']+methods+['weather_missing','wind_dir_missing','precip_missing']].to_csv(out/'forward_estimates.csv',index=False,float_format='%.12g')
def report(g,group):
 for m in methods:
  h=g.high;f=g[m]>=T;e=g[m]-g.truth
  nh=int(h.sum());nl=len(g)-nh;miss=int((h&~f).sum());fa=int((~h&f).sum())
  yield dict(group=group,method=m,n=len(g),sites=g.site.nunique(),dates=g.date.nunique(),highs=nh,lows=nl,misses=miss,false_alarms=fa,miss_rate=miss/nh if nh else None,false_alarm_rate=fa/nl if nl else None,mae=e.abs().mean(),bias_on_highs=e[h].mean(),hidden_highs=int((h&(g.peak<T)).sum()),hidden_recovered=int((h&(g.peak<T)&f).sum()))
summary=[]
for title,sub in [('pooled',o),('2019',o[o.year==2019]),('2020',o[o.year==2020]),('heavy',o[o.dens==3]),('medium',o[o.dens==2]),('nearest<=50',o[o.near_km<=50]),('nearest>50',o[o.near_km>50])]:
 summary.extend(report(sub,title))
pd.DataFrame(summary).to_csv(out/'forward_scores.csv',index=False)
print(pd.DataFrame(summary).iloc[:6].round(4).to_string(index=False))
s['month']=s.date.str[:7]
# stress test holding out one calendar month at a time, not a confidence interval
loo=[]
for month in sorted(o.date.str[:7].unique()):
 g=o[o.date.str[:7]!=month]
 loo.extend(report(g,month))
pd.DataFrame(loo).to_csv(out/'omit_month.csv',index=False)
s['temp_missing']=s.temp_mean_f.isna();s['wind_speed_missing']=s.wind_mean_kt.isna()
s.groupby('year').agg(n=('site','size'),temperature_missing=('temp_missing','sum'),wind_speed_missing=('wind_speed_missing','sum'),wind_direction_missing=('wind_dir_missing','sum'),precipitation_missing=('precip_missing','sum'),no_weather=('weather_missing','sum')).to_csv(out/'weather_coverage.csv')
