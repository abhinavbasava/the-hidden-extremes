"""Exploratory hold-one-year-out sensitivity, including future years to train on purpose. No forward claim."""
from pathlib import Path
import sys
p=Path(__file__).resolve().parent
src=(p/'generate.py').read_text()
common=src[:src.index("meta={'scope'")]
# Same parameterization, transformations and selectors as the chronological experiment.
exec(compile(common,str(p/'generate.py'),'exec'))
y=pd.read_csv(Path(sys.argv[1])/'pilot/comparator_training.csv',usecols=['truth']).truth
results=[]
for yr in (2018,2019,2020):
 tr=d[d.year!=yr].copy(); te=d[d.year==yr].copy()
 assert not set(te.index).intersection(tr.index)
 tr['truth']=y.loc[tr.index]
 preds={'idw':np.expm1(te.log_idw).round(10)}
 for j,(name,features,groups) in enumerate([('neighbors',base,[0]),('plume',base,[2,3]),('weather',base+wx,[2,3])]):
  point=pd.Series(index=te.index,dtype=float)
  for density in groups:
   a=tr[tr.dens==density] if density else tr
   b=te[te.dens==density] if density else te
   med=a[features].median()
   model=fit_model(a[features].fillna(med).values,a.truth.values)
   point.loc[b.index]=generate(model,b[features].fillna(med).values,np.random.default_rng(yr*100+j*10+density))[:,4]
  assert np.isfinite(point).all()
  preds[name]=point
 truth=y.loc[te.index];h=truth>=35.5;hidden=h&(np.expm1(te.log_max_nb).round(2)<35.5)
 for name,est in preds.items():
  results.append(dict(year=yr,arm=name,high=h.sum(),low=(~h).sum(),miss=(est[h]<35.5).sum(),fp=(est[~h]>=35.5).sum(),hidden=hidden.sum(),hidden_caught=(est[hidden]>=35.5).sum(),mae=(est-truth).abs().mean()))
r=pd.DataFrame(results);print(r.to_string(index=False))
assert r[r.arm=='idw'].miss.sum()==396
assert r[r.arm=='idw'].fp.sum()==384
r.to_csv(OUT/'holdout_year.csv',index=False)
