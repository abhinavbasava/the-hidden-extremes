"""Independent v8 diagnostics, no API calls or source downloads.
Usage: python audit_v8.py /path/to/extracted/smoke_project_v8
Requires numpy, pandas, scipy. Writes no changes to the project.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binom, t

ap=argparse.ArgumentParser(); ap.add_argument('root',type=Path); args=ap.parse_args()
r=args.root
e=pd.read_csv(r/'episodes/candidate_smoke_episodes_v2.csv')
e=e[e.eligible & (e.region=='West')].copy()
e['month']=pd.to_datetime(e.start).dt.month
print('AUTOMATED candidate counts, not adjudicated or neighbor-QC eligible:')
for m in (7,6,5):
    a=e[e.month.between(m,10)]; g=a.groupby('family_id').n_site_days.sum()
    print(m,dict(episodes=len(a),families=len(g),candidate_high_site_days=int(g.sum()),families_ge10=int((g>=10).sum()),families_ge5=int((g>=5).sum()),largest_share=float(g.max()/g.sum())))
review=pd.read_csv(r/'episodes/review_sheet.csv')
print('Human decisions recorded:',int(review.decision.notna().sum()),'of',len(review))
d=pd.read_csv(r/'pilot/comparator_training.csv'); x=d[d.smoke_usg].copy();x['cluster']=x.region+'|'+x.date;x['n']=x.groupby('cluster').site.transform('size');x['miss']=x.idw<35.5
x['count_band']=pd.cut(x.n,[0,1,3,10,np.inf]); print('\nHistorical eligible high counts by broad region-date:');print(x.groupby('count_band',observed=True).miss.agg(['size','sum','mean']).to_string());print('Equal region-date miss rate:',x.groupby('cluster').miss.mean().mean())
# Structural ceiling: positive-weight IDW cannot exceed its largest input.
x['max_neighbor']=np.expm1(x.log_max_nb); x['ceiling']=x.max_neighbor <35.5-1e-8
for label,g in [('all',x),('West May-Oct',x[(x.region=='West') & pd.to_datetime(x.date).dt.month.between(5,10)])]:
    print('\n',label); print(g.groupby('ceiling').miss.agg(['size','sum','mean']).to_string()); assert g.loc[g.ceiling,'miss'].all()
# Exact counterexample for percentile intervals: IID family effects are 1 with
# probability .1, 0 otherwise. A sample of all zeros has a degenerate [0,0]
# interval even though the population mean is +.10; equivalence within .05 false.
print('\nIllustrative small-cluster counterexample, not project performance:')
for n in (17,20,23,30):
    p=.1; k=np.arange(n+1); prob=binom.pmf(k,n,p)
    lo=binom.ppf(.025,n,k/n)/n; hi=binom.ppf(.975,n,k/n)/n
    lo90=binom.ppf(.05,n,k/n)/n; hi90=binom.ppf(.95,n,k/n)/n
    print(n,dict(all_zero=float(prob[0]),exact_percentile_95_coverage=float(prob[(lo<=p)&(hi>=p)].sum()),false_equivalence_at_5pt=float(prob[(lo90>-.05)&(hi90<.05)].sum())))
