"""Proposed source QC audit, NOT a frozen replacement. Run on original AirData daily CSVs.
EPA advisory 2024-08-26: exclude method codes 236/238 for parameter 88101.
Produces current-style and corrected site-day tables plus paired threshold changes.
Requires team review of handling of inconsistent rows, monitor metadata and source hashes.
"""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
STATES={'West':['California','Oregon','Washington','Idaho','Montana','Nevada','Utah','Arizona','New Mexico','Colorado'],'Southeast':['North Carolina','Virginia','South Carolina','Tennessee','Georgia']}
REG={s:r for r,ss in STATES.items() for s in ss}
COLS=['State Code','County Code','Site Num','POC','Latitude','Longitude','Sample Duration','Date Local','Event Type','Observation Percent','Arithmetic Mean','State Name','Local Site Name','Method Code']

def clean(d):
    d=d[d['State Name'].isin(REG)&d['Sample Duration'].isin(['24 HOUR','24-HR BLK AVG'])&(d['Event Type'].fillna('None')!='Excluded')&(d['Observation Percent']>=75)].copy()
    d['site']=d['State Code'].astype(str).str.zfill(2)+'-'+d['County Code'].astype(str).str.zfill(3)+'-'+d['Site Num'].astype(str).str.zfill(4)
    d['date']=d['Date Local']; d['region']=d['State Name'].map(REG)
    return d

def aggregate(d,corrected):
    if corrected:
        code=pd.to_numeric(d['Method Code'],errors='coerce')
        if code.isna().any(): raise ValueError('Missing method codes; inspect before rebuilding')
        d=d[~code.isin([236,238])].copy()
        # Each POC gets one vote, even with duplicate daily summary rows.
        # Distinct values within one POC/day need a documented choice.
        q=d.groupby(['site','date','POC'],as_index=False).agg(**{'Arithmetic Mean':('Arithmetic Mean','median'),'State Name':('State Name','first'),'Local Site Name':('Local Site Name','first'),'Latitude':('Latitude','first'),'Longitude':('Longitude','first'),'region':('region','first'),'value_versions':('Arithmetic Mean','nunique')})
        conflicts=int(q.value_versions.gt(1).sum())
        if conflicts: print(f'WARNING: {conflicts} retained POC-days have inconsistent concentrations; inspect before freezing.')
        d=q
    return d.groupby(['site','date'],as_index=False).agg(pm25=('Arithmetic Mean','median'),n_instruments=('POC','nunique'),state=('State Name','first'),site_name=('Local Site Name','first'),lat=('Latitude','first'),lon=('Longitude','first'),region=('region','first'))

def compare(old,new):
    z=old[['site','date','region','pm25','n_instruments']].merge(new[['site','date','pm25','n_instruments']],on=['site','date'],how='outer',suffixes=('_old','_new'),indicator=True,validate='one_to_one')
    z['status']=np.select([z._merge.eq('left_only'),z._merge.eq('right_only'),z.pm25_old.ge(35.5)&z.pm25_new.lt(35.5),z.pm25_old.lt(35.5)&z.pm25_new.ge(35.5),~np.isclose(z.pm25_old,z.pm25_new,atol=1e-9,rtol=0)],['removed','added','high_to_low','low_to_high','changed_same_class'],default='unchanged')
    return z

def main():
    ap=argparse.ArgumentParser();ap.add_argument('files',nargs='+');ap.add_argument('--out',required=True);a=ap.parse_args();o=Path(a.out);o.mkdir(parents=True,exist_ok=True)
    olds=[];news=[];rows=[]
    for f in a.files:
        d=clean(pd.read_csv(f,usecols=COLS,low_memory=False));c=pd.to_numeric(d['Method Code'],errors='coerce');old=aggregate(d,False);new=aggregate(d,True)
        olds.append(old);news.append(new);rows.append({'file':str(f),'retained_old_rows':len(d),'original_stream_rows':int(c.isin([236,238]).sum()),'old_site_days':len(old),'corrected_site_days':len(new)})
    old=pd.concat(olds,ignore_index=True);new=pd.concat(news,ignore_index=True);z=compare(old,new);z.to_csv(o/'site_day_changes.csv.gz',index=False);new.to_csv(o/'corrected_site_days.csv.gz',index=False);pd.DataFrame(rows).to_csv(o/'source_counts.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False)); print(z.status.value_counts().to_string()); print('PROPOSED audit output. Reconcile POC conflicts and regenerate all dependent files before freezing.')
if __name__=='__main__':main()
