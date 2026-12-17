"""Exploratory exclusion of target-state training labels, two test years."""
from pathlib import Path
import sys
sys.argv=['generate.py','..']
ns={'__file__':'evidence/generate.py'}
exec(Path('evidence/generate.py').read_text().split('meta={')[0],ns)
import pandas as pd, numpy as np, hashlib
d=ns['d'].copy()
d['state']=d.site.str[:2]
rows=[]
for year in [2019,2020]:
    prior=d[d.year<year].copy()
    y=pd.read_csv(ns['src'],usecols=['year','truth'])
    prior['truth']=y.loc[y.year<year,'truth'].reindex(prior.index)
    for state,test in d[d.year==year].groupby('state'):
        train=prior[prior.state!=state]
        assert train.date.max()<test.date.min()
        assert not set(train.site)&set(test.site)
        features=ns['base']
        model=ns['fit_model'](train[features].values,train.truth.values)
        pred=ns['generate'](model,test[features].values,np.random.default_rng(16))
        for a,b in zip(test.itertuples(),pred):
            code=hashlib.sha256(a.site.encode()).hexdigest()[:12]
            rows.append((code,a.date,state,len(train),model[0].n_components,b[4],b[6]))
g=pd.DataFrame(rows,columns='site_code date state train_n k median_blocked risk'.split())
assert len(g)==6665 and not g.isna().any().any()
keys=['site_code','date']
m=pd.read_csv('evidence/Hidden_Extremes_Local_Generated.csv')
t=pd.read_csv('evidence/forward_estimates.csv')
f=g.merge(m,on=keys,validate='1:1').merge(t,on=keys,validate='1:1')
assert len(f)==6665
s=f[f.peak<35.5].copy()
out=[]
for col in ['neighbors_prob_high','risk','peak','idw']:
    for label,x in [('all',s),('CA',s[s.state=='06']),('other',s[s.state!='06'])]:
        p=x.sort_values([col]+keys,ascending=[False,True,True]).head(round(.1*len(x)))
        out.append((col,label,len(x),len(p),(x.truth>=35.5).sum(),(p.truth>=35.5).sum(),
                    (p.truth>=55.5).sum()))
z=pd.DataFrame(out,columns='score region pool reviewed highs found over55'.split())
z.to_csv('results/state_check.csv',index=False)
print(z.to_string(index=False))
print(f.groupby(['state',f.date.str[:4]])[['train_n','k']].first())
