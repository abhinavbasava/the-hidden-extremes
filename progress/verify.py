"""Verify document navigation, citation counts and study results."""
import re
import fitz
import pandas as pd

for label, pages in [('Paper', 17), ('Poster', 1), ('Progress_Check', 18)]:
    with fitz.open(f'Hidden_Extremes_{label}.pdf') as doc:
        assert len(doc) == pages
        for pg in doc:
            words = pg.get_text()
            assert not re.search(r'\bTSA\b|Technology Student Association|Design and source credits|Team G|�|Panther Creek|Pratyush|Abhinav', words, re.I)
            assert all(w[0]>=0 and w[2]<=pg.rect.width+.5 and w[1]>=0 and w[3]<=pg.rect.height for w in pg.get_text('words'))
            assert not list(pg.widgets())
        if pages >= 17:
            links = doc[1].get_links()
            assert len(links) == (15 if pages == 18 else 14)
            assert [int(x['page']) for x in links[:14]] == [3,4,6,*range(7,18)]
            if pages == 18:
                assert links[-1]['page'] == 17 and doc.get_toc()[-1][2] == 18
            for i in range(2,17):
                assert str(i+1) == doc[i].get_text(clip=fitz.Rect(0,741,612,790)).strip()
                assert int(doc[i].get_links()[0]['page']) == 2
            assert len({x['uri'] for x in doc[16].get_links() if 'uri' in x}) == 13
            assert set(re.findall(r'\[(\d+)\]', doc[16].get_text())) == set(map(str,range(1,14)))
            assert 'ChatGPT and Claude' in doc[15].get_text()
        if pages in (1,18):
            assert doc[-1].rect == fitz.Rect(0,0,1440,810) and len(doc[-1].get_links()) == 8
            assert '67 of 68' in doc[-1].get_text()
    print(label, 'passed')

import numpy as np
d=pd.read_csv('evidence/Hidden_Extremes_Local_Generated.csv')
assert d.shape==(6665,24)
d=d.merge(pd.read_csv('evidence/forward_estimates.csv'),on=['site_code','date','trained_through'],validate='one_to_one')
assert len(d)==6665 and d.site_code.nunique()==220 and d.date.nunique()==215
assert (d.date.str[:4].astype(int)>d.trained_through).all()
s=d[d.peak<35.5].copy()
h=s[s.truth>=35.5]
assert len(s)==4081 and len(h)==68 and (d.truth>=35.5).sum()==1736
assert (h.weather_median>=35.5).sum()==1 and len(h[h.truth>=40])==43
assert (h[h.truth>=40].weather_median<35.5).all()
x=d[d.site_code.eq('066f5bebe1c5')&d.date.between('2020-10-22','2020-10-23')].sort_values('date')
assert x.truth.tolist()==[302.5,295.2] and x.peak.tolist()==[125.7,24.9] and round(x.weather_median.iloc[-1],2)==21.92
for method,miss,false,mae in [('idw',262,288,9.54),('peak',68,916,18.94),('neighbors_median',297,254,9.57),('plume_median',278,274,9.46),('weather_median',302,260,9.78)]:
 flagged=d[method]>=35.5
 assert ((d.truth>=35.5)&~flagged).sum()==miss
 assert ((d.truth<35.5)&flagged).sum()==false
 assert round((d[method]-d.truth).abs().mean(),2)==mae
for arm,full,highs in [('neighbors',87.6,86.4),('plume',88.0,87.4),('weather',85.5,81.5)]:
 inside=d.truth.between(d[arm+'_p05'],d[arm+'_p95'])
 assert round(100*inside.mean(),1)==full and round(100*inside[d.truth>=35.5].mean(),1)==highs
for subset,k,counts in [(s,408,[28,32,35]),(s[~s.date.str.startswith('2020-09')],261,[17,20,17])]:
 for method,count in zip(['idw','peak','neighbors_prob_high'],counts):
  b=subset.sort_values([method,'site_code','date'],ascending=[False,True,True]).head(k)
  assert (b.truth>=35.5).sum()==count
  if k==261:assert (b.truth>=55.5).sum()==dict(idw=5,peak=6,neighbors_prob_high=1)[method]
state=pd.read_csv('results/state_check.csv')
assert state.query("region=='all'").set_index('score').found.to_dict()==dict(neighbors_prob_high=35,risk=32,peak=32,idw=28)
cal=pd.read_csv('results/calibration_by_review.csv').query("subset=='selected'").set_index('model')
assert round(cal.loc['neighbors','expected'],1)==49.3 and cal.loc['neighbors','observed']==35
assert (h.truth>h.weather_p95).sum()==43
assert (d.weather_median<0).sum()==10
print('Study checks passed')
