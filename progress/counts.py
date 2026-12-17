from pathlib import Path
import pandas as pd,numpy as np
pre=pd.read_csv('../pilot/comparator_training.csv')
u=pre.loc[pre.smoke_usg].copy()
u['hidden']=np.expm1(u.log_max_nb).round(2)<35.5
u['miss']=u.idw<35.5
u['km']=np.exp(u.log_near_km).round(1)
assert (len(u),u.miss.sum(),u.hidden.sum())==(2339,397,120)
assert u.hidden.le(u.miss).all() and u.loc[u.hidden,'site'].nunique()==48
assert u.loc[u.hidden&u.site.str.startswith('06-')].shape[0]==93
assert u.loc[u.hidden&(u.region=='West')].site.nunique()==47
bridge=u.groupby(['year','region']).agg(highs=('miss','size'),misses=('miss','sum'),hidden=('hidden','sum'))
bridge.to_csv('results/scope.csv')
assert bridge.hidden.tolist()==[51,1,1,67]
bands=pd.cut(u.km,[10,25,50,150.1],right=False)
dist=u.groupby(bands,observed=True).agg(highs=('miss','size'),misses=('miss','sum'),hidden=('hidden','sum'))
assert dist.values.tolist()==[[1085,141,34],[793,137,39],[461,119,47]]
dist.to_csv('results/distance.csv')
P=pd.read_csv('results/state_check.csv')
assert P.found.tolist()==[35,23,10,32,17,11,32,20,10,28,18,10]
Q=pd.read_csv('hidden_pairs.csv')
assert len(Q)==68 and (Q.weather_median>=35.5).sum()==1
assert (Q.weather_p95<Q.truth).sum()==43
assert len(Q[Q.site_code!='066f5bebe1c5'])==62
assert ((Q.site_code!='066f5bebe1c5')&(Q.weather_median>=35.5)).sum()==1
gen=pd.read_csv('evidence/Hidden_Extremes_Local_Generated.csv')
obs=pd.read_csv('evidence/forward_estimates.csv')
paired=gen.merge(obs,on=['site_code','date','trained_through'],validate='1:1')
low=paired[paired.peak<35.5]
votes=low[['weather_draw1','weather_draw2','weather_draw3']].ge(35.5).sum(axis=1)
draw_table=[]
for label,flag in [('Fitted median',low.weather_median>=35.5),('At least two of three draws',votes>=2),('Any of three draws',votes>=1),('Fitted 95th percentile',low.weather_p95>=35.5)]:
    draw_table.append([label,int(flag.sum()),int((flag&(low.truth>=35.5)).sum()),int((flag&(low.truth<35.5)).sum())])
assert [r[1:] for r in draw_table]==[[2,1,1],[27,1,26],[199,15,184],[500,37,463]]
assert ((votes>=2)&(low.weather_median>=35.5)&(low.truth>=35.5)).sum()==1
pd.DataFrame(draw_table,columns=['rule','flagged','hits','false']).to_csv('results/draw_decisions.csv',index=False)
