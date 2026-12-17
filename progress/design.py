import math,os,textwrap,fitz
import pandas as pd,numpy as np
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor as color
for n,f in dict(R='ibm-plex-sans/IBMPlexSans_400Regular',B='ibm-plex-sans/IBMPlexSans_700Bold',M='dm-mono/DMMono_400Regular',S='lora/Lora_400Regular',I='lora/Lora_400Regular_Italic',T='lora/Lora_700Bold').items():fm.registerFont(TTFont(n,'fonts/'+f+'.ttf'))
ink='#211F1B'; teal='#37414A'; red='#AD400E';mut='#595B59';hair='#D6D3CD';sand='#F5F3ED';light='#F1EFEA'; white='#FFFFFF'; peach='#FBEDE6'
navy='#303331';flame='#FF865D';ice='#ACCADB'
def label(x,y,s,co=teal):t(x,y,s,9.6,'B',co)
def leader(x,y,w,s):
 t(x,y,s,10.4,'B',ink,limit=w)

D=pd.read_csv('evidence/Hidden_Extremes_Local_Generated.csv').merge(pd.read_csv('evidence/forward_estimates.csv'),on=['site_code','date','trained_through'],validate='1:1')
A=pd.read_csv('hidden_pairs.csv');R=pd.read_csv('review_results.csv')
assert len(A)==68 and len(D)==6665 and A.truth.max()==295.2 and (A.weather_median>=35.5).sum()==1
assert (A.truth>=55.5).sum()==15 and (A.truth>A.weather_p95).sum()==43
assert ((D.peak<35.5)&(D.weather_median>=35.5)).sum()==2
assert (D.weather_median<0).sum()==10
def start(name,w,h,sc=1):
 global c,W,H,scale
 W,H,scale=w,h,sc
 c=Canvas(name+'.pdf',pagesize=(w*sc,h*sc));c.scale(sc,sc);c.setTitle('The Hidden Extremes');c.setAuthor('')
def rect(x,y,w,h,co):
 c.setFillColor(color(co));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,x1,y1,co=hair,l=.65,dash=None):
 c.setStrokeColor(color(co));c.setLineWidth(l);c.setDash(dash or []);c.line(x,H-y,x1,H-y1);c.setDash([])
def dot(x,y,r,co):
 c.setFillColor(color(co));c.circle(x,H-y,r,stroke=0,fill=1)
def t(x,y,s,z=11,f='R',co=ink,a=0,limit=None):
 s=str(s);w=fm.stringWidth(s,f,z);x-=w*a
 if x<0 or x+w>W or (limit and w>limit) or y>H:print('wide',c.getPageNumber(),s,w,limit)
 c.setFillColor(color(co));c.setFont(f,z);c.drawString(x,H-y,s)
def p(x,y,s,w=504,z=11.6,ld=17,f='R',co=ink,stop=None):
 for l in simpleSplit(s,f,z,w):t(x,y,l,z,f,co,limit=w+.1);y+=ld
 if stop and y-ld>stop:print('long',c.getPageNumber(),s[:22],y-ld,stop)
 return y-ld
def h(y,s,x=54):t(x,y,s,15.2,'B',ink,limit=504)
def cap(y,s,stop=None):p(54,y,s,504,9.9,13.4,'R',mut,stop)
def para(y,s,stop=None):p(54,y,s,504,11.6,17,'R',ink,stop)
def pg(k,title):
 c.showPage();n=c.getPageNumber();c.bookmarkPage('p%d'%n);c.addOutlineEntry(title,'p%d'%n)
 t(54,40,k,10.4,'R',mut);t(558,40,'The Hidden Extremes',10.3,'I',ink,1);line(54,52,558,52,hair,.7)
 t(53,100,title,min(30,503/fm.stringWidth(title,'T',1)),'T',ink,limit=505)
 t(306,761,str(n),11.2,'S',ink,.5)
 if n!=2:
  c.linkRect('Return to contents','p2',(286,15,326,48),thickness=0)
def table(y,head,rows,widths,dy=33,z=10.4,numeric=(),bold=(),x=54):
 assert sum(widths)+x<=W
 for i,row in enumerate([head]+rows):
  if i in bold:rect(x,y,sum(widths),dy,light)
  if i==0:rect(x,y,sum(widths),dy,navy)
  b=x
  for j,(w,s) in enumerate(zip(widths,row)):
   font='B' if i==0 or i in bold or j==0 else 'R'
   if j in numeric and i>0:font='M'
   zz=z if i else min(z,10)
   ls=simpleSplit(str(s),font,zz,w-12)
   if len(ls)*(zz+2)>dy-1:print('cell',c.getPageNumber(),s)
   for q,l in enumerate(ls):t(b+(w-6 if j in numeric else 6),y+dy/2+zz*.34+(q-(len(ls)-1)/2)*(zz+2),l,zz,font,white if not i else teal if i in bold else ink,int(j in numeric),w-11)
   b+=w
  y+=dy;line(x,y,x+sum(widths),y,ink if i==0 else hair,.85 if i==0 else .55)
 return y
def pairs(x,y,w,ht):
 # identical scales across the poster and portfolio
 L=x+41; U=x+w-11; poster=W>1000
 def Y(v):return y+ht*(1-math.log(v/5)/math.log(320/5))
 t(x,y-25,'Daily PM2.5 (µg/m³), log scale',12.6 if poster else 10.2,'B',mut)
 dot(x+w-284,y-29,3.1,red);t(x+w-274,y-25,'Measured',12.6 if poster else 10.5,'B',red)
 rect(x+w-175,y-32,6,6,teal);t(x+w-163,y-25,'Weather model median',12.6 if poster else 10.5,'B',teal)
 for v in [5,10,20,35.5,75,150,300]:
  a=Y(v);line(L,a,U,a,ink if v==35.5 else hair,1 if v==35.5 else .5,[3,2] if v==35.5 else None);t(L-6,a+3,v,11 if poster else 9.1,'M',ink if v==35.5 else mut,1)
 for i,r in enumerate(A.itertuples()):
  a=L+4+i*(U-L-8)/67;b=Y(r.truth);e=Y(r.weather_median)
  line(a,b,a,e,'#9DAEAA',.95);dot(a,b,2.5,red);rect(a-2.2,e-2.2,4.4,4.4,teal)
  if r.weather_median>=35.5:
   line(a,e-4,a,Y(85),teal);t(a+5,Y(85)+3,'Only detection',12 if poster else 10,'B',teal)
 t(U-14,Y(295.2)+3,'295.2',12 if poster else 10.3,'B',red,1)
 t(L,y+ht+18,'Lowest measured high',11.5 if poster else 9.5,'R',mut);t(U,y+ht+18,'Highest',11.5 if poster else 9.5,'R',mut,1)
def trade(x,y,w,dy=32):
 poster=W>1000; space=130 if poster else 104; u=(w-space)/2
 for j,(s,vs) in enumerate([('Misses / 1,736 highs',[15.1,3.9,17.1,16,17.4]),('False alarms / 4,929 lows',[5.8,18.6,5.2,5.6,5.3])]):
  a=x+space+j*u;t(a,y,s,13.8 if poster else 11.3,'B',ink,limit=u)
  for i,(v,name) in enumerate(zip(vs,['IDW','Highest neighbor','Neighbors','Plume','Weather'])):
   b=y+dy*(i+1)
   if not j:t(x,b,name,12.8 if poster else 10.4,'B')
   rect(a,b-8,u-54,8,'#E6ECEB');rect(a,b-8,(u-54)*v/20,8,ink if not j else grey);t(a+u-8,b,'%.1f%%'%v,12.2 if poster else 10.1,'M',ink,1)
  for q in [0,10,20]:t(a+(u-54)*q/20,y+dy*5+17,str(q)+'%',10.6 if poster else 8.7,'R',mut,.5)
def budget(x,y,w,ht):
 a=x+23;b=x+w-95
 def X(v):return a+(b-a)*v/816
 def Y(v):return y+ht*(1-v/55)
 for v in [0,10,20,30,40,50]:
  line(a,Y(v),b,Y(v));t(a-7,Y(v)+3,v,9.4,'M',mut,1)
 for v in [41,204,408,816]:t(X(v),Y(0)+16,v,9.5,'M',mut,.5)
 line(X(408),y,X(408),Y(0),mut,.65,[2,2])
 for k,co,label in [('neighbors_prob_high',teal,'Neighbors'),('idw',grey,'IDW')]:
  pts=R[(R['sample']=='all')&(R.score==k)]
  prev=None
  for r in pts.itertuples():
   cur=X(r.k),Y(r.found)
   if prev:line(*prev,*cur,co,1.9)
   dot(*cur,3.1,co) if co==teal else rect(cur[0]-2.8,cur[1]-2.8,5.6,5.6,co)
   if r.k==408:t(cur[0]+5,cur[1]+(-7 if co==teal else 13),r.found,10.7,'B',co)
   prev=cur
  t(b+7,cur[1]+3,label+'  '+str(r.found),10.5,'B',co)
 t(x,y-8,'Hidden highs found (of 68)',10.7,'B',ink);t((a+b)/2,Y(0)+34,'Records reviewed',10,'B',mut,.5)
grey='#737D83'
exec(open('counts.py').read())
def mapplot(x,y,w):
 from reportlab.lib.utils import ImageReader
 from io import BytesIO
 f=fitz.open('map.svg')
 page=f[0]; pix=page.get_pixmap(matrix=fitz.Matrix(6,6));height=w*pix.height/pix.width
 c.drawImage(ImageReader(BytesIO(pix.tobytes('png'))),x,H-y-height,w,height)
def distplot(x,y,w):
 u=w/504
 t(x,y,'Nearest monitor',10.3*u,'B',mut); t(x+125*u,y,'Share of highs missed by IDW',10.3*u,'B',mut);t(x+w,y,'Misses / highs',10.3*u,'B',mut,1)
 for i,((n,m,h),nm) in enumerate(zip(dist.values,['10 to <25 km','25 to <50 km','50 to 114.5 km'])):
  b=y+(30+i*33)*u;t(x,b,nm,11*u,'B');length=218*u
  rect(x+125*u,b-9*u,length,10*u,sand)
  rect(x+125*u,b-9*u,length*m/n/.3,10*u,grey)
  rect(x+125*u,b-9*u,length*h/n/.3,10*u,red)
  t(x+388*u,b,f'{100*m/n:.1f}%',10.8*u,'M',ink,1);t(x+w,b,f'{m} / {n:,}',10.8*u,'M',ink,1)
 for a in [0,10,20,30]:t(x+(125+218*a/30)*u,y+117*u,str(a)+'%',9.3*u,'R',mut,.5)
 rect(x,y+133*u,8*u,8*u,red);t(x+13*u,y+141*u,'Every neighbor below the cutoff',10.1*u,'B',red)
 rect(x+240*u,y+133*u,8*u,8*u,grey);t(x+253*u,y+141*u,'At least one neighbor at or above it',10.1*u,'B',mut)
def stateplot(x,y,w):
 s=w/504
 for j,title in enumerate(['All sites','California','Other states']):
  a=x+s*(185+j*116)
  t(a,y,title,11.2*s,'B',ink,.5)
  t(a,y+17*s,str([408,227,181][j])+' checks',9.9*s,'R',mut,.5)
  for k,method in enumerate(['neighbors_prob_high','risk','peak','idw']):
   subset=P[P.score==method].iloc[j];v=int(subset.found)
   b=y+(47+k*34)*s
   if not j:t(x,b,['Original model','State excluded','Highest neighbor','IDW'][k],10.8*s,'B')
   rect(a-45*s,b-8*s,70*s,8*s,sand);rect(a-45*s,b-8*s,v*70*s/40,8*s,red if k==1 else grey)
   t(a+47*s,b,v,10.6*s,'M',ink,1)
