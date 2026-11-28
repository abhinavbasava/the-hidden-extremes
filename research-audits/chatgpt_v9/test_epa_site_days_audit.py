import pandas as pd
from epa_site_days_audit import clean,aggregate,compare
base={'State Code':6,'County Code':1,'Site Num':1,'Latitude':35.,'Longitude':-120.,'Sample Duration':'24-HR BLK AVG','Date Local':'2020-09-01','Event Type':'None','Observation Percent':100,'State Name':'California','Local Site Name':'fixture'}
# Raw/corrected streams plus another instrument; corrected value crosses threshold.
d=pd.DataFrame([{**base,'POC':1,'Method Code':238,'Arithmetic Mean':50},{**base,'POC':2,'Method Code':738,'Arithmetic Mean':30},{**base,'POC':3,'Method Code':170,'Arithmetic Mean':35}]);d=clean(d)
o=aggregate(d,False);n=aggregate(d,True);assert o.pm25.iloc[0]==35 and n.pm25.iloc[0]==32.5;assert n.n_instruments.iloc[0]==2
# Duplicate summaries for one POC no longer double-weight that POC.
d=pd.concat([d,d.iloc[[1]],d.iloc[[1]]]);assert aggregate(d,True).pm25.iloc[0]==32.5
# Explicit threshold crossing fixture.
d.loc[d['Method Code']==170,'Arithmetic Mean']=40
assert compare(aggregate(d.drop_duplicates(),False),aggregate(d,True)).status.iloc[0]=='high_to_low'
print('PASS: EPA method exclusion, one vote per POC, threshold-change detection (synthetic fixture)')
