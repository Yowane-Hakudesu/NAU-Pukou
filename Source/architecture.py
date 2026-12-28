"""Modular envelope and individual figure-ground plans. All offsets are in metres."""
from geom import *
rr=random.Random(483)
rooms=['RoomGrey','RoomDark','RoomBlue','RoomPale','RoomWarm']
def window():
 return rr.choices(rooms,weights=[35,29,11,15,10])[0]
def plate(m,x,y,z,w,h,ma,a=0):
 u,v=rot(w*.5,0,a)
 m.face(ma,(x-u,y-v,z),(x+u,y+v,z),(x+u,y+v,z+h),(x-u,y-v,z+h))
def plane(m,x,y,z,w,h,ma,a=0):
 o=at(x,y,a,0,.021)
 plate(m,*o,z-.057,w+.11,h+.12,'Steel',a)
 plate(m,x,y,z,w,h,ma,a)
def envelope(m,x,y,z,w,d,h,ma='Academy',a=0,hit=True):
 # Plinth runs into the ground to mask small grade changes near corners.
 m.box(x,y,z-.48,w,d,h+.48,ma,a)
 if hit and m.group!='future':
  # Ground floor socle, inset to avoid a coplanar seam at the facade.
  deep=2.93 if m.code in ['A-01','A-03','CUL-02','D-C12','A-13','A-14'] else 1.289
  if z<=.126 and w>2 and d>2:
   m.box(x,y,z-deep,w-.096,d-.096,deep-.38,'StoneBorder',a)
   m.box(x,y,z-.528,w+.038,d+.038,.134,'Edge',a)
  blocker(m.code,x,y,z-.35,w,d,h+.35,a,m.frame)
def cornice(m,x,y,z,w,d,a=0,kind='hip',extra=.73,pitch=1.74):
 m.box(x,y,z-.4,w+.41,d+.41,.26,'Edge',a)
 m.box(x,y,z-.14,w+2*extra,d+2*extra,.34,'Cap',a)
 m.box(x,y,z+.2,w+2*extra+.04,d+2*extra+.04,.122,'Zinc',a)
 if kind in ['hip','steep']:
  W=w+2*extra;D=d+2*extra
  m.roof(x,y,z+.322,W,D,pitch,'Slate',a)
  b=a if w>=d else a+90
  L=max(W,D);K=min(W,D);ridge=max(0,L-K*.87)
  for f in (-1,1):
   s=(*at(x,y,b,f*ridge/2,0),z+.31+pitch)
   for t in (-1,1):m.beam(s,(*at(x,y,b,L*f/2,K*t/2),z+.36),.15,.12,'Zinc')
  m.box(x,y,z+.29+pitch,max(.05,ridge),.235,.15,'Zinc',b)
 else:
  m.box(x,y,z+.33,w-.43,d-.43,.08,'RoofFelt' if kind=='flat' else 'ServiceGrey',a)
  for c in (-1,1):
   m.box(*at(x,y,a,0,c*d/2),z+.32,w+.34,.26,.4,'Cap',a)
   m.box(*at(x,y,a,c*w/2,0),z+.32,.26,d-.13,.4,'Cap',a)
def services(m,x,y,z,w,d,a=0):
 # Mechanical enclosures, grille and condensers
 for j in range(max(1,int(w/24))):
  X,Y=at(x,y,a,-w*.32+j*19,0)
  m.box(X,Y,z,3.75,min(d*.46,5.2),1.33,'ServiceGrey',a)
  m.box(X,Y,z+1.33,3.97,min(d*.46,5.2)+.22,.12,'Lime',a)
  for s in (0,1):
   p,q=at(X,Y,a,2.93+s*1.5,.5)
   m.box(p,q,z,1.41,1.39,1.13,'Lime',a)
   m.pillar(p,q,z+1.13,.54,.026,'Steel',10)
def baywall(m,x,y,a,L,n,f,z=0,style='school',ma='Academy',width=None,front=False,skip=None):
 isd=style in ['dorm','residence','future']
 detail=style in ['school','civic','theatre','glass','refectory']
 full=style in ['glass','theatre','civic','refectory']
 depth={'dorm':.77,'residence':.55,'school':.38,'glass':.25,'civic':.59,'theatre':.49}.get(style,.22)
 modules=width or (3.49 if isd else (4.71 if full else 4.08))
 k=max(1,round((L-.8)/modules));step=(L-.82)/k
 def pt(u,yoff):return at(x,y,a,u,-yoff)
 def bx(u,off,t,w,d,h,mat):m.box(*pt(u,off),z+t,w,d,h,mat,a)
 if detail or front:
  for j in range(k+1):
   s=step*(j-k/2)
   if skip and abs(s)<skip-1:continue
   if isd and j%2:continue
   bx(s,depth*.48,.13,.175 if isd else (.31 if full else .37),depth+.06,n*f-.51,'Lime' if j%4 else ma)
 for level in range(n):
  z1=level*f
  base=.73 if isd else (.38 if full else .78)
  h=f-base-(.36 if full else .57)
  if level==n-1 and detail and not full:
   bx(0,.02,z1+.09,L-.1,.14,f-.54,'GlassDark')
  for j in range(k):
   s=step*(j-(k-1)/2)
   if skip and abs(s)<skip:continue
   w=step*(.71 if isd else (.859 if full else .733))
   p=pt(s,.091)
   plane(m,*p,z+z1+base,w,h,window(),a)
   if detail or isd or k<8:
    for t in ((-1,1) if detail else (0,)):
     plate(m,*pt(s+t*w*.165,.112),z+z1+base,.05,h,'Alu' if not isd else 'Silver',a)
    plate(m,*pt(s,.121),z+z1+base+h*.71,w,.05,'Alu' if detail else 'Silver',a)
   if detail:
    bx(s,.15,z1+base-.15,w+.32,.35,.134,'Cap')
    if j%3==0 and level>0 and not full:
     plate(m,*pt(s-w*.313,.104),z+z1+base+h*.68,w*.30,h*.32,'Screen',a)
   if isd and front and style!='future':
    # Short precast balcony fronts and metal upper rails
    plate(m,*pt(s,depth+.016),z+z1+.14,step-.09,.63,'Cap' if level%3!=1 else 'Edge',a)
    plate(m,*pt(s+step*.27,depth+.028),z+z1+.825,.041,.387,'Steel',a)
    if rr.random()<.23:
     bx(s+step*.285,.28,z1+2.31,.77,.46,.49,'ServiceGrey')
     plate(m,*pt(s+step*.285,.517),z+z1+2.36,.54,.37,'StoneBorder',a)
  if front and isd:
   bx(0,depth*.56,z1,L+.27,depth+.19,.16,ma)
   for t in [.82,1.14]:bx(0,depth,z1+t,L-.28,.059,.055,'Steel')
  elif style!='future':
   bx(0,.065,z1+f-.29,L+.12,.252,.207,'Edge' if level else 'Sand')
def hall(m,x,y,w,d,n=4,f=3.82,style='school',ma='Academy',roof='hip',a=0,z=0,ends=True,skip=None):
 h=n*f+.43
 envelope(m,x,y,z,w,d,h,ma,a)
 m.box(x,y,z-.32,w+.29,d+.29,.76,'Granite' if style in ['civic','theatre'] else 'StoneBorder',a)
 for t in ([0,180,90,270] if ends else [0,180]):
  L,dist=(w,d/2) if t%180==0 else (d,w/2)
  X,Y=at(x,y,a+t,0,-dist)
  if t%180 and style in ['dorm','residence','future']:
   for i in range(n):
    plane(m,*at(X,Y,a+t,0,-.059),z+i*f+.54,1.26,2.05,window(),a+t)
   for s in [-1,1]:
    m.box(*at(X,Y,a+t,s*(L/2-1),-.11),z,.26,.28,h-.27,'Edge',a+t)
  else:
   baywall(m,X,Y,a+t,L,n,f,z,style,ma,front=(t==0),skip=skip if not t else None)
 cornice(m,x,y,z+h,w,d,a,roof,.95 if style in ['civic','school','theatre'] else .51,(2.3 if roof=='steep' else 1.65) if min(w,d)>11 else .96)
 if roof=='flat' and min(w,d)>10:services(m,x,y,z+h+.41,w,d,a)
 return h
def stair_tower(m,x,y,w,d,h,a=0,hip=False,mat='Lime',crest=True):
 envelope(m,x,y,0,w,d,h,mat,a)
 for t in [a,a+90,a-90,a+180]:
  W,D=(w,d) if t%180==a%180 else (d,w)
  def bx(u,o,z,ww,dd,hh,mt):m.box(*at(x,y,t,u,-D/2-o),z,ww,dd,hh,mt,t)
  bx(0,.079,.77,W*.196,.17,h-2.17,'GlassDark')
  if crest:
   bx(0,.29,h-4.42,2.48,.65,2.55,'Zinc')
   bx(0,.66,h-4.29,2.2,.1,2.29,'Steel')
   p=lambda X,Z:(*at(x,y,t,X,-D/2-.75),h-3.14+Z)
   m.line([p(-1,0),p(0,1),p(1,0),p(0,-1),p(-1,0)],.064,.069,'Nickel')
  else:
   for i in range(1,round(h/3.3)):
    bx(0,.19,i*3.3,W*.21,.07,.16,'Cap')
 cornice(m,x,y,h,w,d,a,'hip' if hip else 'flat',.45,1.05)
def portico(m,x,y,w,h,name='',a=0,ma='Deyi',steps=3,wide=False):
 def pt(u,d):return at(x,y,a,u,-d)
 def bx(u,o,z,ww,dd,hh,mt):m.box(*pt(u,o),z,ww,dd,hh,mt,a)
 bx(0,1.21,-.18,w,3.6,.58,'Paver')
 for j in range(steps):bx(0,3.12+j*.361,-.24,w,.41,.62-j*(.4/steps),'Edge')
 bx(0,.32,.4,w-.6,.31,h-.76,'GlassDark')
 for i in evenly(-.41*w,.41*w,max(4,round(w/1.36))):bx(i,.52,.4,.083,.084,h-.79,'Alu')
 for q in [2.79,3.57,h-.81]:bx(0,.52,q,w-.56,.1,.086,'Nickel')
 for u in [-1,1]:
  bx(u*(w/2-.43),1.53,.4,.86,3.17,h-.39,ma)
  if wide:m.pillar(*pt(u*.27*w,2.58),.36,.36,h-.38,'Cap',14)
 bx(0,1.63,h-.77,w+.31,3.69,.86,ma)
 bx(0,1.63,h+.08,w+.76,3.96,.24,'Cap')
 bx(0,1.65,h+.32,w+.7,3.86,.12,'Zinc')
 if name:
  bx(0,3.47,h-1.57,w-.96,.3,1.58,'Lime')
  label(name,*pt(0,3.66),h-.77,1.27 if len(name)<=5 else 1.,'Ink',a,parent=m.frame,group=m.group,script=True)
 for u in [-.27,0,.27]:bx(u*w,2.46,h-.846,.42,.42,.072,'Ceiling')
def pad(m,w,d,mat='Paver',margin=3.):
 if m.group=='future':return
 m.box(0,0,-.92,w+2*margin,d+2*margin,.899,'StoneBorder')
 m.box(0,0,-.029,w+2*margin,d+2*margin,.048,mat)
def site(code,title,k,u,v,z,w,d,H,a,levels,certainty='B',note='',gr=None):
 t=catalog(code,title,k,u,v,z,w,d,H,a,levels,certainty,note)
 return Mesh(title+' · '+code,gr or k,t,code=code)


def academics():
 from academic_detail import hui,centre
 # The Min group. Twin ridges and dissimilar covered passageways at the ends.
 for i,(name,u,v,z,w,d) in enumerate([('敏达楼',916.5,1282.5,5.24,71.4,45.6),('敏行楼',977.7,1347.3,3.31,70.8,45.6),('敏知楼',1069.9,1364.3,1.34,59.7,45.2)]):
  with site('T-%02d'%(i+1),name,'class',u,v,z,w,d,20.73,0,'3–4') as m:
   pad(m,w,d,margin=3.9)
   southw=w-19.65;northw=w-22.42
   for s,ww in [(-1,southw),(1,northw)]:
    x=-w/2+ww/2+(.3 if s<0 else 3.19);y=s*(d/2-6.59)
    hall(m,x,y,ww,12.82,4 if i in (0,2) and s>0 else 3,4.13,'school','Academy','steep')
    if s<0:portico(m,x-1.,y-6.43,12.52,5.2,'',wide=True)
   W=w/2
   hall(m,W-10.13,0,32.72,16.37,3,4.16,'civic','Deyi','flat',90)
   for y in (-17.79,17.79):
    stair_tower(m,W-5.44,y,8.75,8.38,16.78 if i!=2 else 18.2,hip=(i==2),crest=False)
   portico(m,W-1.92,0,14.27,8.69,name,90,wide=True)
   for sy in (-1,1):
    m.box(W+1.68,sy*9.78,.24,.84,1.18,12.03,'Deyi')
    m.box(W-11.6,sy*14.89,.17,13.8,4.42,10.26,'Academy')
    m.box(W-11.6,sy*14.89,10.42,14.2,4.92,.28,'Zinc')
   hall(m,-W+6.18,0,d-22,9.57,3,3.95,'glass','Deyi','flat',-90)
   stair_tower(m,-W+6,8.36,6.15,6.78,18.1,hip=i==2,crest=False)
   m.box(-1.47,0,.027,w-39,13.73,.08,'Grass')
   for j in [-1,1]:instance('garden',j*(w-46)*.31,0,.08,6.3,parent=m.frame)
   for j in range(5):m.box(W-12+j*2.33,0,13.41,.38,13.7,.42,'Lime')
 for i,(name,u,v,z,w,d,n) in enumerate([
  ('文济楼',982,829,4.86,57,45,4),('文心楼',995.4,902.6,3.64,55,49,4),
  ('竞慧西楼',1068.7,1025.1,2.49,56.9,47,4),('竞慧东楼',1150.9,1025.1,2.49,56.9,47,4),
  ('竞秀北楼',1220,1127.5,1.48,65,53,5),('竞秀南楼',1227.2,1215.8,1.34,67,53,5)]):
  with site('T-%02d'%(i+4),name,'class',u,v,z,w,d,n*3.92+3.48,0,n) as m:
   pad(m,w,d,margin=3.4)
   if i in (2,3):
    hui(m,1 if i==2 else -1);continue
   mirror=1 if i in [0,1,2] else -1
   if i>=4:mirror=1
   span= w-13.3;xx=-mirror*6.61;D=d/2-6.93;W=w/2-7.68
   for s in [-1,1]:
    hall(m,xx,s*D,span,13.73,n,3.88,'school','Academy','steep')
    stair_tower(m,-mirror*(w/2-2.57),s*D,5.53,7.45,n*3.88+1.54,crest=i>=2)
    for j in (-1,1):
     m.box(xx+span*j*.435,s*(D+6.8),.03,1.1,1.1,n*3.88,'Lime')
   hall(m,mirror*W,0,d-1,13.94,n-1 if i>=4 else n,3.94,'civic','Academy','hip',90*mirror)
   frontang=90*mirror if i<2 else -90*mirror
   portico(m,mirror*(W+(6.91 if i<2 else -6.91)),0,min(17.,d-27),8.59,name if i<2 else name[:2]+'楼',frontang,'Deyi',wide=True)
   if i in [0,1]:
    stair_tower(m,mirror*(W-2),D-1,9,9,n*3.95+3.5,hip=True,crest=False)
    label(name,-w/2-.42,5.3,10,1.44,'Ink',-90,True,m.frame,True,'class')
   else:
    # Open gallery, permeable at ground level
    for t in [-1,1]:
     m.box(-mirror*(w/2-7),t*(D-6.8),.02,2,2,10.63,'Deyi')
    X=-mirror*(w/2-6.42)
    for k in [4.19,8.1,11.94]:
     m.box(X,0,k,4.07,d-19,.27,'Cap')
     for s in [-1,1]:
      m.box(X+1.96*s,0,k+.21,.13,d-19,.82,'Deyi')
      m.box(X+1.96*s,0,k+1.22,.059,d-19,.074,'Steel')
    for q in np.linspace(-D+7,D-7,5):
     m.pillar(X-1,q,0,.27,12.06,'Cap',10)
    if i>=4:
     for g in range(7):
      m.box(W+6.17,-10.09+3.24*g,(n-1)*3.94+.72,4.16,.28,.66,'Lime')
    m.box(0,0,.03,15,9,.36,'Lime')
    m.box(0,0,.39,14.6,8.63,.04,'Clover')
    instance('garden',-1,0,.39,6.9,parent=m.frame)
 # Freestanding lecture pavilions of the teaching groups
 for j,(title,u,v,z,w,d,h,ang) in enumerate([
  ('学术报告厅',896.7,1226.4,6.4,24.2,20.8,2,0),('文心小剧场',1027,938,3.16,23.2,22.7,2,0),
  ('竞秀北楼 · 阶梯教室',1199.3,1083,1.59,25.9,24.2,2,0),('竞秀楼 · 中厅',1225,1170.5,1.43,25.2,24.6,3,0),
  ('竞慧楼 · 连廊',1110.6,1006.8,2.49,24,18.9,3,0)]):
  with site('T-%02d'%(10+j),title,'class',u,v,z,w,d,h*4.6+2.69,ang,h,'B') as m:
   pad(m,w,d,margin=2.12)
   if j in (3,4):
    centre(m,j==4);continue
   hall(m,0,0,w-1.2,d-2,h,4.69,'theatre','Deyi','hip' if j else 'flat')
   if j<=1:
    m.arc(0,-1,.01,d*.38,d*.54,-172,-8,h*4.43,'Council',32)
    for a in range(-162,-12,12):
     plane(m,*pol(d*.54+.078,a,0,-1),2.89,2.03,4.36,window(),a+90)
    m.arc(0,-1,h*4.43,d*.37,d*.60,-172,-8,.43,'Lime',32)
   if not j:portico(m,0,-d/2-1.12,11.6,4.4,title)
 log('academic groups')
def administration():
 import eastern
 eastern.east()
 for i,(name,u,v,z,w,d,a,n) in enumerate([
  ('东区配楼',1547,1126.8,9.26,19.37,20.,11,3),('教学附楼 · 东区',1548,1199,6.3,47.,19.,-60,4),
  ('先锋润泽书局',1423,1246,6.1,36.,29.,6,2),('金培中心',1435,902,6.04,39.,50.,-4,5),
  ('东区配套楼',1515,1253,7.2,34,15,-18,3),('沁园书院',1517,1056,5.4,32,16,29,4),
  ('校内服务楼',1286,1012,2.97,36.2,22,104,3)]):
  if i in (1,2,3,5):continue
  with site('A-%02d'%(4+i),name,'admin' if i!=2 else 'cultural',u,v,z,w,d,4*n+2.1,a,n,'C') as m:
   pad(m,w,d,margin=2.48)
   hall(m,0,0,w,d,n,3.97,'school' if i!=2 else 'theatre','Academy' if i!=2 else 'Council','hip' if i in (1,2,4,6) else 'flat')
   if i in (0,2,3,5):portico(m,0,-d/2,9.24,4.46)
   if i==3:stair_tower(m,-12,-17,8,8,23.13,hip=True,crest=False)
 log('offices')


def housing():
 # These labels are internal model IDs. Except for the 2025 works, no inference
 # about official building numbers or assignment of residents is made.
 import residence
 residence.build()
 for i,(u,v,w,d,n,z,area) in enumerate([(1379.9,929.5,56.1,18.54,6,3.56,6241.04),(1302,939.4,70.3,17.66,8,3.69,9934.94),(1312.8,878.4,91.8,17.58,9,3.57,14520.84)]):
  with site('D-N0'+str(i+1),'新建学生宿舍 · '+str(i+1)+'号楼','dorm',u,v,z,w,d+1.6,n*3.34+2.79,0,n,'B',f'项目资料载 {n} 层，建筑面积 {area:.2f} 平方米。单体与位置匹配按屋顶尺度推断。','dorm/新建公寓') as m:
   pad(m,w,d+2,'Concrete',3)
   h=hall(m,0,0,w,d,n,3.34,'residence','Lime','flat',ends=False)
   for s in (-1,1):
    x=s*(w/2+.06)
    m.box(x,0,.047,.188,d+.07,h-1.031,'WarmEnd')
    m.box(x,0,.027,.234,d+.066,3.84,'Zinc')
    m.box(x,0,3.861,.249,d+.069,.07,'Edge')
    for j in range(1,n):
     m.box(x+s*.048,0,j*3.34,.162,d+.12,.033,'Edge')
     for k in ([-1,1] if i==1 else [0]):
      y=k*1.051
      m.box(x+s*.159,y,j*3.34,.121,1.84,3.341,'Zinc')
      m.box(x+s*.265,y,j*3.34+.993,.118,1.02,1.519,'RoomPale' if j%3 else 'RoomBlue')
      m.box(x+s*.329,y,j*3.34+1.977,.061,1.072,.062,'Cap')
      m.box(x+s*.311,y,j*3.34+.881,.27,1.216,.139,'Alu')
    m.box(x+s*.115,0,h-.981,.416,d+.561,.912,'Zinc')
    m.box(x+s*.157,0,h-.073,.489,d+.915,.225,'Lime')
    m.box(x-s*1.342,0,h+.156,4.96,7.506,.645,'RoofFelt')
    for q in range(5):
     m.box(x-s*1.513,1.382*q-2.68,h+.781,.936,1.299,.859,'Snow')
     m.box(x-s*1.513,1.382*q-2.68,h+1.641,.731,.754,.055,'Steel')
   for s in [-1,1]:
    stair_tower(m,s*(w/2-4.27),d/2-3.02,6.05,8.07,h+1.27,mat='College',crest=False)
   portico(m,0,-d/2,10.2,4.7)
   for x in evenly(-w/2+7.07,w/2-7.07,round(w/5.1)):
    m.box(x,-d/2-.41,.51,.23,1.3,h-.72,'Cap')
   for j in range(2):
    for l in range(round((w-13)/2.52)):
     x=-w/2+7.4+l*2.52
     m.box(x,-5.22+2.46*j,h+.77,2.36,2.11,.11,'Skyglass2')
 with site('D-N04','公寓附属用房','dorm',1291.9,908,3.57,11.9,12,4.36,0,1,'C','附属小单体按公告建筑面积估算') as m:
  hall(m,0,0,11.9,12,1,3.76,'low','College','flat')
 for j,(u,v,w,d,a) in enumerate([(1300,769,47,16,0),(1360,781,48,16,0),(1300,824,47,16,0),(1360,834,48,16,0),
  (1638,1165,64,17.6,29),(1706,1127,41,17.6,29),(1665,1213,64,17.6,29),(1733,1175,41,17.6,29)]):
  with site('P-'+str(j+1).zfill(2),f'规划宿舍 · 地块{1+j//4} 概念体{j%4+1}','future',u,v,2.66 if j<4 else -.6,w,d,24.8,a,7,'P','按批前公示意向布局，层数、实际建造与使用状态未确认。默认关闭。') as m:
   hall(m,0,0,w,d,7,3.26,'future','College','hip')
   stair_tower(m,w/2-4,0,6.1,16.29,24.4,crest=False)
 log('residential courts')
def catering():
 from refectories import canteens
 canteens()
 log('dining')

def culture():
 # The bell tower and the two splayed wings are landmarks in the northeast view.
 with site('CUL-02','大学生活动中心','cultural',789.6,695.7,20.4,112,62,40.69,0,'2–3','B','钟塔高度按远景对照估计。') as m:
  m.prism([(-57,19),(45,8),(54,-10),(17,-48),(-21,-39),(-51,10)],-1.16,1.26,'Edge','Paver')
  for xx,yy,ww,aa in [(3,13,110,-7),(-18,-7,59,-54)]:
   H=hall(m,xx,yy,ww,16.42,2,5.31,'glass','Lime','hip',aa)
   for k in range(13):m.box(*at(xx,yy,aa,0,-8.97),5.61+k*.327,ww,.183,.162,'Lamella',aa)
   for q in evenly(-.49*ww,.49*ww,round(ww/5.4)):
    m.pillar(*at(xx,yy,aa,q,-9.23),0,.22,10.99,'Lime',10)
   m.box(*at(xx,yy,aa,0,-9.06),10.72,ww+2.31,3.18,.28,'Lime',aa)
  hall(m,-20,9,25,24,3,4.15,'civic','Academy','flat')
  x,y=-13.6,12.56
  envelope(m,x,y,0,6.18,6.18,36.94,'Lime')
  m.box(x,y,36.94,6.42,6.42,4.91,'Steel')
  for a in (0,90,180,270):
   for q in (-1,1):
    m.box(*at(x,y,a,q*2.82,-3.13),0,.42,.53,41.73,'Cap',a)
   m.box(*at(x,y,a,0,-3.14),19.82,1.24,.21,15.12,'Zinc',a)
   for l in (-1,1):m.box(*at(x,y,a,l*1.17,-3.29),37.22,.22,.26,4.5,'Cap',a)
   q=lambda i,j:(*at(x,y,a,i,-3.38),39.41+j)
   m.face('GlowSign',q(-2,0),q(0,-2),q(2,0),q(0,2))
   m.line([q(-2,0),q(0,2),q(2,0),q(0,-2),q(-2,0)],.16,.16,'Silver')
  m.box(x,y,41.78,6.89,6.89,.22,'Zinc')
  m.pillar(15,-11,.1,6.05,.19,'Granite',32)
  m.pillar(15,-11,.29,5.59,.037,'WaterStill',32)
  for j in range(7):
   a=360*j/7
   m.rod((*pol(2.9,a,15,-11),.24),(*pol(.22,a+46,15,-11),4.6),.48,'Silver',7,.064)
  lamp('活动中心广场',15,-11,3.5,237,parent=m.frame)
 import amphitheatre
 amphitheatre.build()
 # Auxiliary study houses in the east garden
 for i,(u,v,a,w,d) in enumerate([(1480,1282,-12,29,12),(1469,1311,-11,29,12),(1228,949,-24,40.6,11.7),
 (1444,847,29,38.6,17.3),(632,671,26,37,9),(1259,1706,1,41,12)]):
  z=[6.8,6.14,1.57,4.,22.2,3][i]
  with site('X-%02d'%(i+1),'园区配楼 '+str(i+1),'cultural',u,v,z,w,d,10.37,a,2,'C','屋面近似，功能待核。') as m:
   pad(m,w,d,margin=1.93)
   hall(m,0,0,w,d,2,3.98,'low','Academy','hip')
def south():
 import cadre
 cadre.build()
 for i,(name,u,v,w,d,z,n,a) in enumerate([
  ('南区 · 研修楼东座',941,1630,44,42,9.89,4,0),('南区 · 研修楼西座',871,1639,96,19,11.61,6,0),
  ('南区 · 研修楼中座',900,1694,84,20,10.86,6,0),('南区 · 研修楼南座',878,1760,143,18,9.93,6,0),
  ('西南组团 A',684,1605,54,19,15.4,5,42),('西南组团 B',710,1633,56,19,15.4,5,42),
  ('西南组团 C',741,1659,57,24,15.15,6,42),('西南组团 D',770,1690,57,24,14.92,6,42),
  ('西南组团 E',721,1704,44,13,15.22,3,-47),('西南组团 F',756,1744,51,13,14.62,3,-47)]):
  if 4<=i<=7:continue
  with site('A-'+str(13+i),name,'admin',u,v,z,w,d,3.7*n+1.45,a,n,'C','轮廓据影像估计，分栋名称为工程内标记。','admin/南片研修组团') as m:
   pad(m,w,d,'Concrete',2.26)
   if not i:
    for s in [-1,1]:
     hall(m,16*s,0,41,10.62,4,3.74,'low','Council','flat',90)
     hall(m,0,16*s,22,10.14,4,3.74,'glass','Deyi','flat')
   else:
    hall(m,0,0,w,d,n,3.72,'low','Council' if i<4 else 'College','flat' if i<8 else 'hip')
    for j in range(max(1,round(w/43.))):
     x=-(w-14)/2+j*42.92+1
     stair_tower(m,x,-d/2+2,6.91,7.41,3.72*n+1.05,mat='Deyi',crest=False)
    portico(m,0,-d/2,10.37,4.37)
 log('south precinct')
def build():
 academics();administration();housing();catering();culture();south()
 import runyuan
 runyuan.north()

