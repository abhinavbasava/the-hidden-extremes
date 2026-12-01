"""Historical model-selection evidence, not independent test or AI performance."""
import sys
from pathlib import Path
import numpy as np,pandas as pd
root=Path(sys.argv[1]);sys.path.insert(0,str(root/'pilot'))
from comparator_lib import fit,predict
x=pd.read_csv(root/'pilot/comparator_training.csv');x['max_nb']=np.expm1(x.log_max_nb);out=[]
for year,g in x.groupby('year'):
  tr=x[x.year.ne(year)]; m=fit(tr,'unweighted');out.append(g.assign(ctx_reg=predict(m,g,'smearing')))
x=pd.concat(out);x['below_ceiling']=x.max_nb<35.5-1e-10
for population,sub in [('all',x),('West all months',x[x.region.eq('West')])]:
  for c,g in sub.groupby('below_ceiling'):
    hi=g[g.smoke_usg];lo=g[g.smoke_below]
    print(population,'all neighbors below' if c else 'a neighbor USG+', 'high',len(hi),'low',len(lo))
    for meth in ['idw','ctx_reg']:
      print(meth,'misses',int(hi[meth].lt(35.5).sum()),'false alarms',int(lo[meth].ge(35.5).sum()),'rate',round(lo[meth].ge(35.5).mean(),5))
# Check case of nonzero paired row disagreement but zero net unit difference
