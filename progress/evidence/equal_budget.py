"""Retrospective ROC diagnostic. Thresholds use observed low labels, so never export as operating rules."""
import pandas as pd,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
d=pd.read_csv(p/'Hidden_Extremes_Local_Generated.csv').merge(pd.read_csv(p/'forward_estimates.csv'),on=['site_code','date','trained_through'],validate='1:1')
assert len(d)==6665
rows=[]
for group,x in [('all',d),('2020',d[d.trained_through==2019]),('omit_sep20',d[~d.date.str.startswith('2020-09')])]:
 h=x.truth>=35.5; hidden=h&(x.peak<35.5)
 budget=int(((x.idw>=35.5)&~h).sum())
 for m in ['idw','peak','trees_all','regression','neighbors_prob_high','plume_prob_high','weather_prob_high']:
  # Strictly above the next negative score. Never split ties or exceed the baseline budget.
  t=x.loc[~h,m].nlargest(budget+1).min()
  f=x[m]>t
  assert (~h&f).sum()<=budget
  rows.append([group,m,budget,int((~h&f).sum()),int((h&~f).sum()),int((f&hidden).sum()),int(h.sum()),int(hidden.sum())])
z=pd.DataFrame(rows,columns='group model budget false_alarms misses hidden_caught highs hidden_highs'.split())
z.to_csv(p/'matched_budget.csv',index=False)
print(z.to_string(index=False))
