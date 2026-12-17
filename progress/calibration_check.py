"""Retrospective check of predicted versus measured highs in equal review lists."""
import pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parent
keys=['site_code','date','trained_through']
a=pd.read_csv(root/'evidence/Hidden_Extremes_Local_Generated.csv')
b=pd.read_csv(root/'evidence/forward_estimates.csv')
d=a.merge(b,on=keys,validate='one_to_one')
assert len(d)==6665 and d.date.str[:4].astype(int).gt(d.trained_through).all()
pool=d[d.peak<35.5].copy()
assert len(pool)==4081
n=round(len(pool)*.10)
report=[]
for arm in ('neighbors','plume','weather'):
    col=arm+'_prob_high'
    assert pool[col].between(0,1).all()
    ranked=pool.sort_values([col,'site_code','date'],ascending=[False,True,True])
    assert ranked.iloc[n-1][col]>ranked.iloc[n][col]
    for part,x in [('selected',ranked.iloc[:n]),('remainder',ranked.iloc[n:]),('pool',ranked)]:
        actual=(x.truth>=35.5).sum()
        report.append([arm,part,len(x),x[col].sum(),actual,x[col].mean(),actual/len(x)])
result=pd.DataFrame(report,columns='model subset records expected observed mean_risk rate'.split())
top=result[result.subset=='selected']
assert top.observed.tolist()==[35,34,33] and top.expected.round(1).tolist()==[49.3,54.3,60.3]
assert result[result.subset=='remainder'].observed.tolist()==[33,34,35]
assert result[result.subset=='pool'].observed.eq(68).all()
result.to_csv(root/'results/calibration_by_review.csv',index=False,float_format='%.10g')
print(result.to_string(index=False))
