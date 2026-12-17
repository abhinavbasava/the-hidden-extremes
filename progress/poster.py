exec(open('design.py').read())
exec(open('sources.py').read())
start('Hidden_Extremes_Poster',1440,810)
t(36,37,'Air quality research',14,'B')
t(1404,37,'Western United States, 2019–2020',13.5,'R',mut,1)
line(36,55,1404,55,hair,.9)
t(33,128,'The Hidden Extremes',52,'T')
t(633,95,'When all selected neighbors read low, the weather model',23.5,'S',ink,limit=771)
t(633,125,'missed 67 of 68 local pollution spikes.',23.5,'S',ink,limit=771)
L=36; A1=408; B=1050; w=347; z=617; v=354
def head(x,y,txt,m):
 line(x,y-27,x+m,y-27,ink,1)
 t(x,y,txt,min(20.7,(m-1)/fm.stringWidth(txt,'T',1)),'T')
def body(x,y,s,width,stop,size=14.6):
 p(x,y,s,width,size,size*1.26,'R',ink,stop)
head(L,190,'A blind spot in the average',w)
body(L,220,'A hidden high is a daily fine-particle reading (PM2.5) of at least 35.5 µg/m³ when all selected neighbors fall below 35.5. Their inverse-distance weighted average (IDW) must also fall below it.',w,300)
mapplot(31,314,166)
t(210,334,'Western U.S., 2018–2020',13.3,'B')
body(210,362,'Orange marks sites with 1 to 6 hidden highs. Gray marks other high sites. Removing 51 cases in 2018 and one in Georgia left 68 of the 120 cases for testing.',171,487,13.6)
head(L,537,'What the models knew',w)
body(L,568,'We hid one daily reading at a time under medium or heavy smoke plumes. The neighbor model used the weighted mean, maximum and nearest distance from 3 to 5 sites, 10–150 km away.',w,650,14.3)
body(L,670,'We added plume density, then weather. Gaussian mixtures trained on earlier years generated three draws per model and site-day. A fitted median of 35.5 or more flagged a high.',w,748,14.3)
head(A1,190,'Only one weather estimate crossed the cutoff',z)
pairs(A1,246,z,181)
p(A1,473,'Each line joins a measurement to its weather-model median. The dashed line marks 35.5 µg/m³. It missed all 43 readings at or above 40.',z,13.7,17.2,'R',mut,503)
head(A1,537,'What did fewer false alarms cost?',z)
trade(A1,569,z,21.7)
p(A1,722,'In 2019–2020, across 6,665 site-days at 220 sites, the weather model made 28 fewer false alarms than IDW but missed 40 more highs. Both scales run from 0 to 20%.',z,13.6,17,'R',mut,750)
head(B,190,'Which files should staff check?',v)
body(B,220,'Suppose staff can retrieve 408 of 4,081 delayed records with low neighbors. How many hidden highs would each ranking find?',v,285)
t(B,311,'Hidden highs found out of 68',13.9,'B')
for i,(s,k) in enumerate([('Neighbor model',35),('Highest neighbor',32),('IDW',28)]):
 y=341+i*25;t(B,y,s,13.7,'R');rect(B+134,y-10,179,10,sand);rect(B+134,y-10,179*k/68,10,red if i==0 else grey);t(B+v,y,k,14,'B',ink,1)
body(B,426,'The neighbor model predicted about 49 highs. Staff would find 35 and spend time checking 373 low readings. When we trained outside each target state, the model and highest-neighbor rule tied at 32.',v,501,14.2)
head(B,537,'What a community needs to see',v)
body(B,568,'Smoke seen by satellite can stay aloft. A low estimate can also hide a local spike. Communities planning clean-air spaces need maps that distinguish measured and estimated values.',v,649,14.3)
body(B,670,'Show the distance to a reporting monitor. Keep the simple rule for comparison until another smoke season shows a reliable gain. A failed monitor may leave no file to retrieve.',v,750,14.3)
line(36,768,1404,768,hair,.8)
t(36,793,'Sources',12.6,'B')
x=104
for k,lab in [(1,'EPA AirData'),(3,'NOAA HMS'),(6,'NOAA ISD-Lite'),(13,'PublicaMundi'),(4,'Considine et al.'),(11,'Liu et al.'),(9,'Roberts et al.'),(10,'Van Calster et al.')]:
 width=fm.stringWidth(lab,'R',12.25)
 t(x,793,lab,12.25,'R',mut);c.linkURL(portfolio_refs[k-1][1],(x,H-798,x+width,H-778))
 x+=width+19
msg='Full bibliography on page 17 of the paper'
assert x+fm.stringWidth(msg,'I',12)<1404
t(1404,793,msg,12,'I',mut,1)
c.showPage();c.save()
