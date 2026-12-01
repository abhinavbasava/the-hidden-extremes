"""Pre-AI design simulation; fixed superpopulation target vs realized family-risk target.
Run python stress_inference.py /path/to/v9 --out results.csv. No API calls.
Each family draws an empirical regional-day risk; site-day dependence is simulated
by blocks of 1 or 5 sharing the same joint outcome. These are sensitivity assumptions.
"""
import argparse
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t, binom
p=argparse.ArgumentParser();p.add_argument('root');p.add_argument('--out',default='stress_results.csv');p.add_argument('--reps',type=int,default=20000);a=p.parse_args();root=Path(a.root)
rng=np.random.default_rng(20261127)
e=pd.read_csv(root/'episodes/candidate_smoke_episodes_v2.csv'); e=e[e.eligible & e.region.eq('West')]; sizes=e.groupby('family_id').n_site_days.sum().to_numpy(); F=len(sizes)
w=pd.read_csv(root/'pilot/comparator_training.csv');w=w[w.region.eq('West') & w.smoke_usg];emp=w.assign(miss=w.idw.lt(35.5)).groupby('date').miss.mean().to_numpy()
# Conditional joint Bernoulli P(A=1,I=1) spans the Frechet bounds.
# Distribution of d is simulated via counts of +1/-1/0 per block.
results=[]
for scen in ['null','uniform +5pp','rare +60pp','heterogeneous +/-20pp']:
  if scen=='null': effects,probs=np.array([0.]),np.array([1.])
  elif scen=='uniform +5pp': effects,probs=np.array([.05]),np.array([1.])
  elif scen=='rare +60pp': effects,probs=np.array([0.,.60]),np.array([.9,.1])
  else: effects,probs=np.array([-.2,.2]),np.array([.5,.5])
  theta=float(np.sum(probs*np.mean(np.clip(emp[:,None]+effects,0,1)-emp[:,None],axis=0)))
  for pairing in ['max overlap','independent','min overlap']:
    for block in [1,5]:
      P=rng.choice(emp,(a.reps,F)); delta=rng.choice(effects,(a.reps,F),p=probs);Q=np.clip(P+delta,0,1)
      J={'max overlap':np.minimum(P,Q),'independent':P*Q,'min overlap':np.maximum(0,P+Q-1)}[pairing]
      pos=Q-J; neg=P-J
      counts=np.maximum(1,np.ceil(np.minimum(sizes,20)/block).astype(int))
      plus=rng.binomial(counts,pos); minus=rng.binomial(counts-plus,np.divide(neg,1-pos,out=np.zeros_like(neg),where=pos<1).clip(0,1)); d=(plus-minus)/counts
      m=d.mean(1);sd=d.std(1,ddof=1);se=sd/np.sqrt(F); h=t.ppf(.975,F-1)*se; h90=t.ppf(.95,F-1)*se; realized=(Q-P).mean(1)
      for guard in [0,5,8]:
        g=(np.count_nonzero(d,axis=1)>=guard)&(sd>1e-12); c=np.abs(m-theta)<=h+1e-12;cr=np.abs(m-realized)<=h+1e-12; eq=(m-h90>-.05)&(m+h90<.05)
        results.append(dict(scenario=scen,pairing=pairing,block=block,guard=guard,families=F,theta=theta,coverage_fixed=float(c.mean()),coverage_realized=float(cr.mean()),verdict_rate=float(g.mean()),coverage_fixed_given_verdict=float(c[g].mean()) if g.any() else np.nan,coverage_realized_given_verdict=float(cr[g].mean()) if g.any() else np.nan,false_eq_fixed_unconditional=float((g&eq).mean()) if abs(theta)>=.05 else np.nan,excludes_zero_given_verdict=float((np.abs(m[g])>h[g]).mean()) if g.any() else np.nan))
r=pd.DataFrame(results);r.to_csv(a.out,index=False)
print('Candidate families:',F,'high rows:',sizes.sum(),'empirical region-days:',len(emp),'sizes:',sizes.tolist())
print(r[(r.guard==5)&(r.block==5)][['scenario','pairing','theta','coverage_fixed','coverage_realized','verdict_rate','coverage_fixed_given_verdict','excludes_zero_given_verdict']].round(4).to_string(index=False))
print('Rare exact counterexample: 24 families, 10% have effect .6, theta .06; guard 5:')
k=np.arange(25);p=binom.pmf(k,24,.1);m=k*.6/24;sd=.6*np.sqrt(k*(24-k)/(24*23));h=t.ppf(.975,23)*sd/np.sqrt(24);g=(k>=5)&(k<24);c=np.abs(m-.06)<=h+1e-12
print('coverage',p[c].sum(),'verdict rate',p[g].sum(),'conditional coverage',p[g&c].sum()/p[g].sum())
print('Sparse symmetric null, exactly 5 nonzero +/- .1 units: all same direction has probability 2/32 = .0625.')
