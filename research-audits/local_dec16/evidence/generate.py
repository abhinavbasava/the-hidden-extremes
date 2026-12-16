"""Generate development data. No calls, scoring keys, evaluation data or test-year labels in model inputs."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import sys,hashlib,json
import numpy as np,pandas as pd,scipy,sklearn
from scipy.special import ndtr,logsumexp
from scipy.stats import multivariate_normal
from sklearn.mixture import GaussianMixture
OUT=Path(__file__).resolve().parent
src=Path(sys.argv[1])/'pilot/comparator_training.csv'
b=src.read_bytes()
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='555ca5e5659d1cd66177a89b46dc5a1497091b8b'
base=['log_idw','log_max_nb','log_near_km']
wx=['temp_mean_f','dewpoint_f','wind_mean_kt']
# Pre-filter by context only. The training file includes every eligible medium/heavy day except pilot targets.
d=pd.read_csv(src,usecols=['year','region','dens','date','site']+base+wx)
d=d[(d.region=='West')&d.dens.isin([2,3])].sort_values(['date','site'])
assert d.year.max()==2020 and not d.duplicated(['site','date']).any()
def fit_model(x,y):
 z=np.column_stack([x,np.arcsinh(y/10.)])
 mu=z.mean(axis=0); sd=z.std(axis=0);z=(z-mu)/sd
 assert np.isfinite(z).all()
 models=[GaussianMixture(n_components=k,n_init=3,max_iter=400,reg_covar=1e-4,random_state=20261216).fit(z) for k in range(1,7)]
 assert all(m.converged_ for m in models)
 bics=[m.bic(z) for m in models]
 return models[np.argmin(bics)],mu,sd,bics
def generate(model,x,rng):
 m,mu,sd,bics=model
 v=(x-mu[:-1])/sd[:-1]
 logw=[];means=[];variances=[]
 for w,a,c in zip(m.weights_,m.means_,m.covariances_):
  a0=a[:-1];cov=c[:-1,:-1];beta=np.linalg.solve(cov,c[:-1,-1])
  logw.append(np.log(w)+multivariate_normal.logpdf(v,a0,cov))
  means.append(mu[-1]+sd[-1]*(a[-1]+(v-a0)@beta))
  variances.append(sd[-1]**2*(c[-1,-1]-c[-1,:-1]@beta))
 logw=np.column_stack(logw);post=np.exp(logw-logsumexp(logw,axis=1,keepdims=True))
 assert np.allclose(post.sum(axis=1),1) and min(variances)>0
 means=np.column_stack(means);sig=np.sqrt(variances)
 def cdf(t):return (post*ndtr((np.asarray(t).reshape(-1,1)-means)/sig)).sum(axis=1)
 def q(p):
  lo=(means-10*sig).min(axis=1);hi=(means+10*sig).max(axis=1)
  for _ in range(48):
   mid=(lo+hi)/2;lt=cdf(mid)<p;lo=np.where(lt,mid,lo);hi=np.where(lt,hi,mid)
  assert np.max(abs(cdf(mid)-p))<1e-7
  return 10*np.sinh(mid)
 # Draw mixture membership and then value from each corresponding conditional Normal.
 sub=np.minimum((rng.random((len(v),3,1))>post.cumsum(axis=1)[:,None,:]).sum(axis=2),len(sig)-1)
 sim=10*np.sinh(np.take_along_axis(means,sub,axis=1)+sig[sub]*rng.normal(size=sub.shape))
 return np.column_stack([sim,q(.05),q(.5),q(.95),1-cdf(np.arcsinh(3.55))])
meta={'scope':'development 2019 and 2020. Analytic quantiles and three synthetic draws. No LLM.','versions':[np.__version__,pd.__version__,scipy.__version__,sklearn.__version__],'fits':[]}
results=[]
for yr in [2019,2020]:
 tr=d[d.year<yr].copy();te=d[d.year==yr].copy()
 # Read only the earlier years' labels into training. Test-year outcomes never enter fit or conditional generation.
 labels=pd.read_csv(src,usecols=['year','truth']).query('year < @yr').truth
 tr['truth']=labels.loc[tr.index]
 assert tr.date.max()<te.date.min() and not tr.truth.isna().any()
 res=pd.DataFrame({'site_code':[hashlib.sha256(str(v).encode()).hexdigest()[:12] for v in te.site],'date':te.date,'trained_through':yr-1},index=te.index)
 for j,(name,features,groups) in enumerate([('neighbors',base,[0]),('plume',base,[2,3]),('weather',base+wx,[2,3])]):
  for density in groups:
   a=tr[tr.dens==density] if density else tr
   b=te[te.dens==density] if density else te
   med=a[features].median()
   model=fit_model(a[features].fillna(med).values,a.truth.values)
   seed=yr*100+j*10+density
   y=generate(model,b[features].fillna(med).values,np.random.default_rng(seed))
   assert np.isfinite(y).all() and (y[:,3]<=y[:,4]).all() and (y[:,4]<=y[:,5]).all()
   assert ((y[:,4]>=35.5)==(y[:,6]>=.5)).all()
   for i,suf in enumerate(['draw1','draw2','draw3','p05','median','p95','prob_high']):res.loc[b.index,name+'_'+suf]=y[:,i]
   meta['fits'].append(dict(year=yr,arm=name,density=density,seed=seed,n_train=len(a),n_generated=len(b),features=features,imputation=med.to_dict(),k=model[0].n_components,bic=model[-1]))
 results.append(res)
f=pd.concat(results)
assert len(f)==6665 and not f.isna().any().any() and not f.duplicated(['site_code','date']).any()
f.to_csv(OUT/'Hidden_Extremes_Local_Generated.csv',index=False,float_format='%.12g')
meta['generated_sha256']=hashlib.sha256((OUT/'Hidden_Extremes_Local_Generated.csv').read_bytes()).hexdigest()
(OUT/'model_record.json').write_text(json.dumps(meta,indent=2))
print(len(f),meta['generated_sha256'])
