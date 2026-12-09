"""Reproduce v13 figure counts and proposed conservative sampling bounds.
Usage: python audit_frame_v13.py /path/to/smoke_project_v13
No AI calls. Sizing data are pre-adjudication, not actual confirmatory results.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(sys.argv[1]); rows=pd.read_csv(root/'pilot/radius_rows_smoke_usg.csv')
for r in (150,200):
    d=rows[rows[f'n_{r}']>=3]; hidden=d[f'max_{r}']<35.5; miss=d[f'idw_{r}']<35.5
    print(r,'radius source:',len(d), 'hidden/missed:',int(hidden.sum()),int((hidden&miss).sum()),'open/missed:',int((~hidden).sum()),int((~hidden&miss).sum()))
    c=pd.read_csv(root/f'episodes/sizing_{r}km/registry_cells.csv')
    low=c[~c.high]; lows=int(np.minimum(15,low.N).sum()); h=c[c.high].copy()
    a=h.N/h.groupby('family_id').N.transform('sum')/h.family_id.nunique()
    for cap in (15,30,50,100,None):
        n=h.N if cap is None else np.where(h.ceiling,h.N,np.minimum(cap,h.N))
        v=((a*a/n)*(n<h.N)).sum(); count=int(n.sum())+lows
        # Full-frame IDW rate is known; only AI miss indicator sampled, range [0,1].
        new=np.sqrt(np.log(40)*v/2); print('high cap',cap,'targets',count,'requests',15*count,'old/new bound pp',round(200*new,3),round(100*new,3))
    led=pd.read_csv(root/f'episodes/sizing_{r}km/exclusion_ledger.csv'); print(led.to_string(index=False))
