"""Read-only audit of v11. No AI requests. Usage: python audit_v11.py PATH_TO_V11 --out OUT_DIR."""
import argparse, pathlib, sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

p=argparse.ArgumentParser();p.add_argument('root',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path,default=pathlib.Path('.'));a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
root=a.root.resolve();sys.path.insert(0,str(root/'pilot'))
from comparator_lib import FEATURES,fit,predict
tr=pd.read_csv(root/'pilot/comparator_training.csv'); result=[]; sized=[]
for radius in (150,200):
 d=pd.read_csv(root/f'episodes/sizing_{radius}km/registry_cells.csv')
 for cap in (5,10,15,20,30,50):
  g=d.copy();g['n']=np.where(g.high & g.ceiling,g.N,np.minimum(g.N,cap));hi=g[g.high].copy();G=hi.family_id.nunique();hi['Nt']=hi.groupby('family_id').N.transform('sum');hi['vmax']=0.0
  m=hi.N>1;hi.loc[m,'vmax']=(hi.loc[m,'N']/hi.loc[m,'Nt'])**2*(1-hi.loc[m,'n']/hi.loc[m,'N'])*(hi.loc[m,'N']/(hi.loc[m,'N']-1))/hi.loc[m,'n']
  sized.append(dict(radius_km=radius,cap=cap,targets=int(g.n.sum()),requests=int(g.n.sum()*15),high_families=G,hidden_highs=int(g.loc[g.high & g.ceiling,'n'].sum()),sample_highs=int(g.loc[g.high,'n'].sum()),sample_lows=int(g.loc[~g.high,'n'].sum()),max_weight=(g.N/g.n).max(),conditional_design_SE_upper_bound=np.sqrt(hi.vmax.sum())/G))
 print(radius,'high family counts',d[d.high].groupby('family_id').N.sum().sort_values().to_dict());print('No lows',sorted(set(d[d.high].family_id)-set(d[~d.high].family_id)))
pd.DataFrame(sized).to_csv(a.out/'budget_precision.csv',index=False)
# exact historical model-selection comparison with existing all-region contextual model;
# exploratory logistic uses West smoke only. No tuning on confirmatory data.
w=tr[(tr.region=='West')&(tr.smoke_usg|tr.smoke_below)].copy();pieces=[]
for y in sorted(w.year.unique()):
 train=w[w.year!=y];test=w[w.year==y].copy()
 lr=make_pipeline(SimpleImputer(strategy='mean',keep_empty_features=True),StandardScaler(),LogisticRegression(class_weight='balanced',max_iter=1000,random_state=2026));lr.fit(train[FEATURES],train.truth>=35.5)
 test['logistic']=lr.predict(test[FEATURES]);test['neighbor_max']=np.expm1(test.log_max_nb)>=35.5-1e-9;test['idw_flag']=test.idw>=35.5;test['frozen_style_regression']=predict(fit(tr[tr.year!=y],'unweighted'),test,'smearing')>=35.5;pieces.append(test)
d=pd.concat(pieces);hi=d.truth>=35.5;ce=~d.neighbor_max
for method in ['logistic','neighbor_max','idw_flag','frozen_style_regression']:
 f=d[method].astype(bool);r=dict(method=method,high=int(hi.sum()),low=int((~hi).sum()),miss=int((hi&~f).sum()),false_alarm=int((~hi&f).sum()),balanced_error=((~f[hi]).mean()+f[~hi].mean())/2,hidden_high=int((hi&ce).sum()),hidden_low=int((~hi&ce).sum()),hidden_recovered=int((hi&ce&f).sum()),hidden_false_alarm=int((~hi&ce&f).sum()));result.append(r)
pd.DataFrame(result).to_csv(a.out/'exploratory_classifier.csv',index=False)
print(pd.DataFrame(result).to_string(index=False));print(pd.DataFrame(sized).round(4).to_string(index=False))
# The symmetric mixture of additive risks is not necessarily a mean-zero mixture after clipping.
p_emp=(tr.loc[(tr.region=='West')&tr.smoke_usg,'idw']<35.5).groupby(tr.loc[(tr.region=='West')&tr.smoke_usg,'date']).mean().values
print('Clipped symmetric control mean:', np.mean((np.clip(p_emp+.05,0,1)+np.clip(p_emp-.05,0,1))/2-p_emp))
print('Static checks: confirmatory mode active unit and eligibility override absent from 13_freeze_plan.py; 07_context.py expects pilot-only columns; examine before generation.')
