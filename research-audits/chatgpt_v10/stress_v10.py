"""Adversarial family-effect scenarios, not a calibrated forecast of AI behavior."""
import numpy as np
from pathlib import Path
import csv
rng=np.random.default_rng(20261128)
F=23; R=3000; B=4999
rows=[]
for bound in (.05,.09):
 for direction in (1,-1):
  vals=np.array([-.02,.02,direction*bound/.1]);probs=[.45,.45,.1]
  x=rng.choice(vals,(R,F),p=probs)
  rare=(np.abs(x)>.1).any(axis=1)
  n_claim=0;n_norare=0;n_guard=0
  # only the no-rare experiments are needed for a lower bound, not total false equivalence
  for row,israre in zip(x,rare):
   if israre:continue
   m=row.mean();se=row.std(ddof=1)/np.sqrt(F)
   if se<=1e-12 or np.count_nonzero(row)<5:continue
   n_guard+=1
   bs=row[rng.integers(0,F,(B,F))];bse=bs.std(1,ddof=1)/np.sqrt(F)
   keep=bse>1e-12; ts=(bs.mean(1)[keep]-m)/bse[keep]
   if len(ts)<=10:continue
   qlo,qhi=np.quantile(ts,[.01,.99]);lo,hi=m-qhi*se,m-qlo*se
   n_claim+=(-bound<lo and hi<bound)
  rows.append(dict(bound=bound,sign=direction,true_mean=float(vals@probs),experiments=R,no_rare_guard_pass=n_guard,claims_without_rare=n_claim/R,prob_no_rare=.9**F))
q1_lower=.9**F-2*.45**F
print('Q1 mean-zero D: +.04/.06 each p=.45, -.45 p=.10; exact false-positive lower bound:',q1_lower)
for r in rows:print(r)
with open(Path(__file__).with_name('stress_v10_results.csv'),'w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
