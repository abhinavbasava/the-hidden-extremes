"""Independent computational audit of archived development estimates.
Exploratory, retrospective. Never reads a pilot or future scoring key.
Run in the extracted directory with Python 3.12, pandas 2.2.3, NumPy
2.3.5, scikit-learn 1.8.0. Existing CSVs under results/ are replaced.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score
root=Path(__file__).resolve().parent
src=root/'evidence';out=root/'results';out.mkdir(exist_ok=True)
g=src/'Hidden_Extremes_Local_Generated.csv'
assert sha256(g.read_bytes()).hexdigest()=='84851623a421e307e2ae20e232e1952767e458c776ed838907731f94a75de182'
key=['site_code','date','trained_through']
data=pd.read_csv(g)
assert data.shape==(6665,24)
d=data.merge(pd.read_csv(src/'forward_estimates.csv'),on=key,validate='one_to_one')
assert len(d)==6665 and not d.duplicated(key[:2]).any()
d['year']=d.date.str[:4].astype(int);d['month']=d.date.str[:7]
d['high']=d.truth>=35.5
assert d.high.sum()==1736 and (d.year>d.trained_through).all()
# Fit one simple, non-generative classifier on the same earlier site-days
# using the same three measurements as the neighbors mixture. No tuning.
a=pd.read_csv(root.parent/'pilot/comparator_training.csv')
a=a[(a.region=='West')&a.dens.isin([2,3])].copy()
a['site_code']=a.site.map(lambda x:sha256(x.encode()).hexdigest()[:12])
fields=['log_idw','log_max_nb','log_near_km']
d=d.merge(a[key[:2]+fields],on=key[:2],validate='one_to_one')
assert len(d)==6665
d['logistic']=np.nan
for year in [2019,2020]:
    tr=a[a.year<year];te=d.year==year
    assert tr.date.max()<d.loc[te,'date'].min()
    model=make_pipeline(StandardScaler(),LogisticRegression(C=1.0,max_iter=1000))
    model.fit(tr[fields],tr.truth>=35.5)
    d.loc[te,'logistic']=model.predict_proba(d.loc[te,fields])[:,1]
assert d.logistic.notna().all()
cols=['idw','peak','logistic','neighbors_prob_high','plume_prob_high','weather_prob_high']
low=d[d.peak<35.5].copy()
assert len(low)==4081 and low.high.sum()==68
def pick(x,n,col):
    return x.sort_values([col,'site_code','date'],ascending=[False,True,True]).head(n)
def sample(x,by,col):
    if by=='pooled':return pick(x,round(len(x)*.1),col)
    # Largest remainder apportionment makes total reviewed identical.
    n=x.groupby(by).size()
    k=n//10
    order=(n%10).sort_values(ascending=False,kind='stable')
    k.loc[order.index[:round(len(x)*.1)-int(k.sum())]]+=1
    return pd.concat([pick(z,k.loc[v],col) for v,z in x.groupby(by)])
rows=[];by_month=[]
for label,x in [('all',low),('without_Sep20',low[low.month!='2020-09']),('2020_only',low[low.year==2020]),('without_CA',low[~low.site_code.isin(a.loc[a.site.str.startswith('06-'),'site_code'])]),('without_Mammoth',low[low.site_code!='066f5bebe1c5'])]:
    for by in ['pooled','month','site_code']:
        for col in cols:
            s=sample(x,by,col)
            assert len(s)==round(len(x)*.1)
            rows.append([label,by,col,len(x),x.high.sum(),len(s),s.high.sum(),len(s)-s.high.sum(),
                         (s.truth>=55.5).sum(),(x.truth>=55.5).sum(),s.high.mean(),s.high.sum()/x.high.sum(),
                         s.loc[s.high,'site_code'].nunique(),s.loc[s.high,'date'].nunique()])
            if label=='all':
                for mo,t in x.groupby('month'):
                    b=s[s.month==mo]
                    by_month.append([by,col,mo,len(t),t.high.sum(),len(b),b.high.sum()])
r=pd.DataFrame(rows,columns='scope budget score pool highs reviewed found lows_found severe_found severe_total precision recall sites_found dates_found'.split())
r.to_csv(out/'review_comparison.csv',index=False)
pd.DataFrame(by_month,columns='budget score month cases highs reviewed found'.split()).to_csv(out/'allocation.csv',index=False)
print(r.query('scope=="all"').iloc[:,:9].to_string(index=False))
# No retrospective ranking needed for the fixed-threshold check.
counts=[]
for col in ['idw','peak','neighbors_median','plume_median','weather_median','regression','trees_neighbors','trees_smoke_calendar_region','trees_all','logistic']:
    flag=d[col]>=(.5 if col=='logistic' else 35.5)
    h=d.high
    counts.append([col,(h&~flag).sum(),(~h&flag).sum(),(h&flag&(d.peak<35.5)).sum(),(~h&flag&(d.peak<35.5)).sum()])
pd.DataFrame(counts,columns='method misses false hidden_hits low_neighbor_false'.split()).to_csv(out/'full_comparison.csv',index=False)
sev=low[low.high].sort_values('truth',ascending=False)
print(sev.groupby('site_code').truth.agg(['size','max']).nlargest(6,'max'))
print('severe by site',sev[sev.truth>=55.5].site_code.value_counts())
print('states',a[a.year>2018].site.str[:2].value_counts())
print('negative draws',int((data.filter(regex='draw')<0).sum().sum()))
print('hidden high dates, locations',sev.date.nunique(),sev.site_code.nunique())
print('2019 only',d[d.year==2019].high.sum())
for col in cols:print(col,average_precision_score(low.high,low[col]))
print('No Sep',r.query('scope=="without_Sep20" and budget=="pooled"')[['score','found','severe_found']])
thresholds=[]
for arm in ['neighbors','plume','weather']:
    for metric in ['median','p95']:
        marked=low[low[arm+'_'+metric]>=35.5]
        thresholds.append([arm,metric,len(marked),marked.high.sum(),len(marked)-marked.high.sum(),(marked.truth>=55.5).sum()])
pd.DataFrame(thresholds,columns='model rule flagged found low_found severe_found'.split()).to_csv(out/'thresholds.csv',index=False)
assert thresholds[-1][2:]==[500,37,463,6]
assert len(low[low.high])==68 and len(low[low.high].site_code.unique())==35
assert r.query("scope=='without_CA' and budget=='pooled' and score in ['idw','peak','neighbors_prob_high']").found.tolist()==[10,10,10]
assert r.query("scope=='all' and budget=='pooled'").found.tolist()==[28,32,30,35,34,33]
