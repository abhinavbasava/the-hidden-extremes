"""PROPOSED pre-generation design, not an approved confirmatory sampler.
Input: a HUMAN-adjudicated, full site-day registry with all required columns.
All outputs contain or reveal reference labels: keep outside generation inputs.
Sampling is SRS without replacement within family x class x neighbor stratum.
Choose caps and seed BEFORE model output and record both partners' approval.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

REQ={'site','date','family_id','episode_id','region','adjudicated_wildfire','hms_medium_heavy','truth_pm25','max_neighbor','n_neighbors'}

def sample(frame, cap, seed, ceiling_high_cap=None):
    if cap < 1 or (ceiling_high_cap is not None and ceiling_high_cap < 1):
        raise ValueError('caps must be positive')
    missing=REQ-set(frame.columns)
    if missing: raise ValueError(f'missing columns: {sorted(missing)}')
    if frame.duplicated(['site','date']).any(): raise ValueError('ambiguous site-day membership; resolve overlaps before sampling')
    for c in ['adjudicated_wildfire','hms_medium_heavy']:
        if not frame[c].isin([True,False]).all(): raise ValueError(f'{c} must be explicit boolean')
    f=frame[frame.adjudicated_wildfire & frame.hms_medium_heavy & (frame.region=='West')].copy()
    if not len(f): raise ValueError('no adjudicated Western smoke-supported observations')
    for c in ['site','date','family_id','episode_id']:
        if f[c].isna().any() or f[c].astype(str).str.strip().eq('').any(): raise ValueError(f'missing {c}')
    if (f.groupby('episode_id').family_id.nunique()!=1).any(): raise ValueError('episode assigned to multiple families')
    for c in ['truth_pm25','max_neighbor','n_neighbors']:
        if not np.isfinite(f[c]).all(): raise ValueError(f'invalid {c}; resolve missing inputs')
    # frame includes only observations with usable neighbors; no silent drop
    if not f.n_neighbors.between(3,5).all(): raise ValueError('registry must contain 3-5 eligible neighbors per row')
    f['date']=pd.to_datetime(f.date,errors='raise').dt.strftime('%Y-%m-%d')
    if not f.date.str[:4].isin([str(y) for y in range(2021,2026)]).all(): raise ValueError('outside confirmatory years')
    f['high']=f.truth_pm25>=35.5;f['ceiling']=f.max_neighbor<35.5
    f=f.sort_values(['family_id','high','ceiling','site','date']).reset_index(drop=True)
    rng=np.random.default_rng(seed);out=[];summary=[]
    for (fam,high,ceiling),g in f.groupby(['family_id','high','ceiling'],sort=True):
        N=len(g); max_n=ceiling_high_cap if high and ceiling else cap
        n=N if max_n is None else min(N,max_n)
        chosen=g.iloc[rng.choice(N,n,replace=False)].copy();chosen['N_cell']=N;chosen['n_cell']=n
        chosen['inclusion_probability']=n/N;chosen['design_weight']=N/n
        out.append(chosen);summary.append(dict(family_id=fam,high=high,ceiling=ceiling,N=N,n=n,pi=n/N))
    s=pd.concat(out,ignore_index=True).sort_values(['family_id','site','date']).reset_index(drop=True)
    s['target_id']=[f'C{i:05d}' for i in range(1,len(s)+1)]
    return s,pd.DataFrame(summary)

def family_rate(s, flags, condition):
    """Family-weighted class rate with design weights; flags aligned with rows.
    For primary high class, unavailable AI outputs are misses by frozen policy.
    For low class, separately show availability and bounded false-alarm rates.
    """
    d=s.loc[condition,['family_id','design_weight']].copy();d['flag']=flags.loc[condition]
    if d.flag.isna().any(): raise ValueError('missing flags; apply explicit missing policy')
    d['weighted']=d.flag*d.design_weight
    g=d.groupby('family_id')[['weighted','design_weight']].sum()
    return g.weighted/g.design_weight

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('registry');p.add_argument('out_dir');p.add_argument('--cap',type=int,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--ceiling-high-cap',type=int)
    a=p.parse_args();s,m=sample(pd.read_csv(a.registry),a.cap,a.seed,a.ceiling_high_cap);out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True)
    s.to_csv(out/'PRIVATE_sampled_registry.csv',index=False);m.to_csv(out/'PRIVATE_sampling_cells.csv',index=False)
    print(f'PROPOSED sample {len(s)} site-days; {s.family_id.nunique()} families; {len(s)*15} planned AI requests. Outputs include truth: NEVER feed to model.')
if __name__=='__main__':main()
