import pandas as pd
from pathlib import Path
p=Path(__file__).resolve().parent
d=pd.read_csv(p/'forward_estimates.csv').merge(pd.read_csv(p/'Hidden_Extremes_Local_Generated.csv'),on=['site_code','date','trained_through'],validate='1:1')
h=d[(d.truth>=35.5)&(d.peak<35.5)]
assert len(h)==68 and len(h[h.weather_median>=35.5])==1
a=[]
for t in [35.5,40,55.5,75,100]:
 s=h[h.truth>=t]
 a.append(dict(minimum_reference=t,hidden=len(s),weather_detected_at_35_5=int((s.weather_median>=35.5).sum()),above_weather_interval=int((s.truth>s.weather_p95).sum())))
pd.DataFrame(a).to_csv(p/'severity.csv',index=False)
print(pd.DataFrame(a))
