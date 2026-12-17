"""Retrospective review exercise. No training or future outcomes."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
def get(name):
    return pd.read_csv(root/'evidence'/(name+'.csv'))
d=get('Hidden_Extremes_Local_Generated').merge(get('forward_estimates'),
    on=['site_code','date','trained_through'],validate='1:1')
assert len(d)==6665 and not d.duplicated(['site_code','date']).any()
assert (d.trained_through<d.date.str[:4].astype(int)).all()
s=d.loc[d.peak<35.5].copy()
s['high']=s.truth>=35.5
assert len(s)==4081 and s.high.sum()==68
scores=['idw','peak','neighbors_prob_high','plume_prob_high','weather_prob_high']
def ranked(x,col):
    # Fixed secondary keys handle rounded ties without using the outcome.
    return x.sort_values([col,'site_code','date'],ascending=[False,True,True])
def report(x,label,fraction):
    k=round(len(x)*fraction)
    for col in scores:
        a=ranked(x,col)
        b=a.iloc[:k]
        yield [label,col,len(a),a.high.sum(),k,b.high.sum(),k-b.high.sum(),
            (b.truth>=55.5).sum(),b.high.mean(),b.high.sum()/a.high.sum(),
            a[col].iloc[k-1]==a[col].iloc[k]]
rows=[]
for f in [.01,.05,.10,.20]:
    rows.extend(report(s,'all',f))
for mo in sorted(s.date.str[:7].unique()):
    rows.extend(report(s[~s.date.str.startswith(mo)],'omit '+mo,.10))
for site in sorted(s.site_code.unique()):
    rows.extend(report(s[s.site_code!=site],'omit '+site,.10))
out=pd.DataFrame(rows,columns='sample score n highs k found low severe precision recall tie'.split())
out.to_csv(root/'review_results.csv',index=False)
for c in scores:
    o=ranked(s,c)
    s[c+'_rank']=pd.Series(range(1,len(o)+1),index=o.index)
s[s.high].sort_values('truth').to_csv(root/'hidden_pairs.csv',index=False)
b=s[s.neighbors_prob_high_rank<=408]
assert len(b)==408 and b.high.sum()==35 and (b.idw_rank>408).sum()>0
assert (s[s.idw_rank<=408].high).sum()==28
if __name__=='__main__':
    print(out.iloc[10:15].to_string(index=False))
    print(pd.crosstab(s[s.high].neighbors_prob_high_rank<=408,s[s.high].idw_rank<=408))
    a=out[out['sample']!='all'].pivot(index='sample',columns='score',values='found')
    diff=a.neighbors_prob_high-a.idw
    print(diff[diff.index.str.contains('-')])
    print(diff[diff.index.str.len()==17].describe())
    print(s.nlargest(3,'truth')[['site_code','date','truth','neighbors_prob_high_rank','weather_prob_high_rank','idw_rank']].to_string(index=False))
