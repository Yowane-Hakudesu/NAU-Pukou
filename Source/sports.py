"""Calibrated track centre lines, stands and court markings. Distances in metres."""
from architecture import *
def line(m,p0,p1,h=.068,ww=.109,mat='Line'):
 m.beam((*p0,h),(*p1,h),ww,.013,mat)
def arc(m,x,y,r,a=0,b=360,n=72,h=.065,w=.11,mat='Line'):
 m.arc(x,y,h-.007,r-w*.5,r+w*.5,a,b,.014,mat,n,cap=False)
def pitch(m,W,D,full=True):
 w=W/2;d=D/2
 for j in range(16):
  m.tile(0,-d+D/16*(j+.5),.054,W,D/16,'Pitch'+str(j%2))
 for s in [-1,1]:
  line(m,(-w,s*d),(w,s*d))
  line(m,(s*w,-d),(s*w,d))
  for p in [-1,1]:
   m.pillar(p*(w+.25),s*(d+.25),.055,.027,1.61,'LineYellow',6)
   m.face('PetalCrimson',(p*(w+.25),s*(d+.25),1.61),(p*(w+.25)-.41,s*(d+.25)+.18,1.43),(p*(w+.25),s*(d+.25),1.29))
  for x,y in [(20.16 if full else 14.,16.5 if full else 11),(9.16 if full else 7.5,5.5 if full else 4.)]:
   for j in [-1,1]:line(m,(j*x,d*s),(j*x,(d-y)*s))
   line(m,(-x,(d-y)*s),(x,(d-y)*s))
  radius=9.15 if full else 6.5
  m.pillar(0,s*(d-(11 if full else 8)),.067,.165,.02,'Line',12)
  arc(m,0,s*(d-(11 if full else 8)),radius,-143 if s>0 else 37,-37 if s>0 else 143,26)
  for q in [-1,1]:
   m.rod((q*3.66,s*d,.04),(q*3.66,s*d,2.49),.062,'Snow',9)
   m.rod((q*3.66,s*d,2.47),(q*3.66,s*(d+1.75),2.07),.042,'Silver',6)
   m.rod((q*3.66,s*(d+1.75),2.07),(q*3.66,s*(d+1.76),.05),.045,'Silver',6)
  m.rod((-3.66,s*d,2.47),(3.66,s*d,2.47),.066,'Snow',9)
  for x in evenly(-3.66,3.66,33):
   m.rod((x,s*(d+1.75),.06),(x,s*(d+1.75),2.03),.0091,'Line',3)
   m.rod((x,s*d,2.45),(x,s*(d+1.75),2.03),.0091,'Line',3)
  for z in evenly(.08,2.04,10):m.rod((-3.66,s*(d+1.75),z),(3.66,s*(d+1.75),z),.0088,'Line',3)
 line(m,(-w,0),(w,0))
 arc(m,0,0,radius)
 m.pillar(0,0,.065,.155,.016,'Line',14)
def stands(t,code,large=True):
 if large:
  import tribune
  tribune.build(t,code)
  return
 X=-39.65
 f=frame(None,X,0,0,-90 if large else 90,t)
 width=132 if large else 66
 rows=12 if large else 7
 with Mesh('弧篷看台' if large else '沁园西看台','sport',f,code=code) as m:
  m.box(0,1.32,-.54,width,10.45,3.12,'Arena')
  m.box(0,-.72,2.57,width+.72,14.5,.33,'Cap')
  for x in np.arange(-width*.5+2.81,width*.5-2,4.1):
   plane(m,x,-3.953,.28,2.34,1.85,'RoomBlue')
  for j in range(rows):
   y=-4.96+j*.86
   z=2.95+j*.38
   m.box(0,y,2.8,width,.89,z-2.8,'Concrete')
   # Aisles break up the shell seats into blocks
   for k in range(round(width/10)):
    delta=width/round(width/10);x=-width/2+delta*(k+.5)
    mat='Seat' if k%4!=2 or j>4 else 'Line'
    m.box(x,y,z,delta-1.05,.58,.23,mat)
    m.box(x,y+.24,z+.22,delta-1.05,.12,.33,mat)
    for l in range(1,int((delta-1.05)/.56)):
     off=x-delta/2+.53+l*.56
     m.box(off,y+.13,z+.07,.036,.43,.39,'Steel')
  back_y=-4.96+rows*.86
  m.box(0,back_y,2.87,width,.42,.98+rows*.38,'Lime')
  for x in evenly(-width/2,width/2,round(width/2)):
   m.pillar(x,-6.19,2.74,.034,1.26,'Nickel',5)
  for z in [3.03,3.43,3.98]:m.box(0,-6.19,z,width,.045,.045,'Zinc')
  blocker(code,0,.3,0,width,11.5,rows*.38+2.97,0,f)
def track(large):
 code='S-01' if large else 'S-02'
 title='润园田径场' if large else '沁园田径场'
 u,v,z,a=(1201.1,846.,1.15,.35) if large else (1446.8,1030.7,3.05,4.8)
 length=400 if large else 300
 r=36.50 if large else 26.0
 A=(length-2*pi*(r+.3))/4
 n=8 if large else 6
 R=r+n*1.22
 t=catalog(code,title,'sport',u,v,z,2*R+5,2*(A+R)+5,19.96 if large else 7.1,a,1,'B',f'{length} m 环道按第一道内缘外 0.30 m 计算，弯道半径、直弯道配比为模型设计值。')
 with Mesh(title+' · 田径场地','sport',t,code=code) as m:
  # Rounded grass apron, rubber and the two differently sized pitches
  stadium=lambda R:ring(R,0,180,60,0,A)+ring(R,180,360,60,0,-A)
  m.prism(stadium(R+2.7),-1.5,1.5,'Concrete')
  m.prism(stadium(R+.54),0,.022,'Track')
  m.prism(stadium(r-.02),.022,.025,'Pitch0')
  for s in [-1,1]:
   start=0 if s>0 else 180
   m.prism(ring(r-.6,start,start+180,48,0,s*A),.046,.004,'CourtRed' if large else 'Pitch0')
  pitch(m,68.0 if large else 46.,105. if large else 81.,large)
  for i in range(n+1):
   R1=r+i*1.22
   for s in [-1,1]:
    arc(m,0,A*s,R1,0 if s>0 else 180,180 if s>0 else 360,96,.046,.061)
    line(m,(R1*s,-A),(R1*s,A),.046,.063)
    if i!=n:
     a=90-90*s+degrees(2*pi*1.22*i/(R1+.3))
     line(m,pol(R1,a,0,s*A),pol(R1+1.22,a,0,s*A),.049,.105)
   for j in range(8):
    for s in [-1,1]:
     h=-A+2*A*j/8
     line(m,(s*R1-.14,h),(s*R1+.14,h),.057,.068,'LineYellow')
  if large:
   for j in range(6):
    for s in [-1,1]:
     y=s*(A+12+j*3.04)
     line(m,(-9.,y),(9.,y),.061,.056)
   m.tile(-17,-A-17.32,.065,2.8,10.4,'Dirt')
  for s in [-1,1]:
   for q in [-1,1]:
    X,Y=(R-3.53)*s,q*(A+21.35)
    m.pillar(X,Y,-.67,.32,19.01,'Silver',10,.156)
    m.box(X,Y,18.25,3.14,.67,2.72,'Steel')
    for i in range(4):
     for j in range(3):
      m.box(X+(i-1.5)*.74,Y-.38*q,18.51+j*.8,.67,.19,.58,'ColdLamp')
    lamp('球场投光',X,Y,17.97,4235 if large else 3130,(.829,.914,1),.82,(-1.75*s,-1.916*q,-1),3.54,t)
  if large:
   import tribune
   tribune.field_extra(m,t)
   for side in (-1,1):
    for q in (-1,1):
     m.pillar(47.491*side,19.441*q,-.133,.155,17.722,'Silver',10,.084)
     for k in (-1,0,1):
      m.box(47.519*side,19.441*q+.795*k,16.433,.61,.705,1.161,'Zinc')
      m.box(47.197*side,19.441*q+.795*k,16.51,.081,.607,1.081,'ColdLamp')
     lamp('润园 · 侧向照明',46.79*side,19.441*q,16.923,2374,(.777,.913,1),.56,(-1.898*side,-.217*q,-1),2.622,t)
   m.box(-.45,r+A+2.1,-.12,12.6,.84,8.6,'Steel')
   m.box(-.45,r+A+1.58,1.76,12.2,.24,6.53,'GlassDark')
   label('润园体育场',-.45,r+A+1.36,5.3,1.21,'Cap',parent=t,group='sport')
 stands(t,code,large)
 log(title,'lap',4*A+2*pi*(r+.30))


def hoop(m,sgn):
 x=0;y=sgn*14.67
 m.box(x,y,0,1.19,1.47,.79,'Jade')
 m.box(x,y,.77,.39,.42,2.86,'CourtGreen')
 m.beam((x,y,2.63),(x,sgn*12.86,3.71),.22,.18,'Jade')
 m.box(x,sgn*12.79,2.94,1.8,.092,1.09,'PaleGreen')
 for s in [-1,1]:m.box(.295*s,sgn*12.72,3.04,.043,.039,.47,'Line')
 for z in [3.04,3.49]:m.box(0,sgn*12.72,z,.64,.046,.044,'Line')
 m.arc(0,sgn*12.43,3.037,.207,.236,0,360,.027,'Orange',18)
 for i in range(9):
  v=40*i
  m.rod((*pol(.218,v,0,sgn*12.43),3.05),(*pol(.138,v+16,0,sgn*12.43),2.72),.006,'Line',3)
def courtproto(key,tennis=False,alt=0):
 with Mesh(key,'proto') as m:
  if tennis:
   w=10.97;d=23.77;ma='CourtBlue'
   m.box(0,0,-.3,16.99,33.96,.36,'CourtGreen')
   m.tile(0,0,.066,w,d,ma)
   for s in [-1,1]:
    m.pillar(s*6.29,0,.065,.05,1.09,'Steel',6)
    line(m,(s*4.115,-d/2),(s*4.115,d/2),.084,.073)
    line(m,(-4.13,s*6.4),(4.13,s*6.4),.084,.068)
   for j in range(12):
    m.box(0,0,.13+j*.081,12.57,.016,.018,'Steel')
   for j in range(57):m.box(-6.28+j*.224,0,.12,.015,.02,.92,'Steel')
   m.box(0,0,1.071,12.59,.032,.073,'Line')
   line(m,(0,-6.4),(0,6.4),.084,.073)
  else:
   w=15;d=28
   m.box(0,0,-.32,18.94,32.5,.382,'CourtRed' if not alt else 'CourtGreen')
   m.tile(0,0,.066,w,d,'CourtGreen' if not alt else 'CourtBlue')
   line(m,(-7.5,0),(7.5,0),.083,.071)
   for s in [-1,1]:
    m.tile(0,s*11.1,.074,4.9,5.8,'CourtRed' if not alt else 'Pitch1')
    hoop(m,s)
    arc(m,0,s*8.2,1.8,n=24,h=.091,w=.073)
    arc(m,0,s*12.43,6.75,192 if s==1 else 12,348 if s==1 else 168,n=42,h=.091,w=.073)
    for t in [-1,1]:
     line(m,(t*2.45,s*8.2),(t*2.45,s*14),.088,.071)
     line(m,(t*6.60,s*11.05),(t*6.60,s*14),.092,.075)
    line(m,(-2.45,s*8.2),(2.45,s*8.2),.093,.075)
   arc(m,0,0,1.8,n=32,h=.092,w=.078)
  for s in [-1,1]:
   line(m,(s*w/2,-d/2),(s*w/2,d/2),.099,.079)
   line(m,(-w/2,s*d/2),(w/2,s*d/2),.099,.079)
def courts():
 courtproto('hoops');courtproto('hoops_blue',False,1);courtproto('tennis',True)
 for i,(name,u,v,z,a,nx,ny,key) in enumerate([
  ('润园篮球场',1176,721,1.92,-1,4,2,'hoops'),('润园网球场',1125,884,1.92,0,2,2,'tennis'),
  ('泽园 · 北篮球场',625.4,960,16.45,-24,5,1,'hoops_blue'),('泽园 · 网球场',618,1026,16.42,-24,3,1,'tennis'),
  ('泽园 · 南篮球场',665,1053,16.16,-24,2,1,'hoops'),('澄园 · 篮球场',601,1358,17.29,18,2,1,'hoops'),
  ('澄园 · 南球场',610,1405,16.82,17,1,1,'hoops'),('沁园 · 篮球场',1548,1057,4.76,27,1,1,'hoops_blue')]):
  dx,dy=(17.1,34.12) if key=='tennis' else (19.09,32.75)
  w=nx*dx;d=ny*dy
  t=catalog(f'S-{i+3:02d}',name,'sport',u,v,z,round(w+2,1),round(d+2,1),8.7,a,1,'B' if i<4 else 'C','球场内部布置和数量按影像近似。')
  with Mesh(name,'sport',t,code=f'S-{i+3:02d}') as m:
   m.box(0,0,-.91,w+2.74,d+2.74,.919,'Concrete')
   for j in range(nx):
    for k in range(ny):
     instance(key,(j-(nx-1)*.5)*dx,(k-(ny-1)*.5)*dy,.009,1,0,'sport',t)
   for ang in [0,90,180,270]:
    W,D=(w,d) if ang%180==0 else (d,w)
    for j in evenly(-W/2,W/2,round(W/2.45)):
     m.pillar(*at(0,0,ang,j,D/2+.43),.015,.056,3.76,'Jade',5)
    for k in range(15):
     m.box(*at(0,0,ang,0,D/2+.43),.221+k*.251,W,.026,.019 if k<14 else .09,'Jade',ang)
   for s in (-1,1):
    for x in evenly(-w/2+2,w/2-2,max(1,round(w/19))):
     m.pillar(x,d/2*s,.03,.084,8.17,'Silver',6)
     m.box(x,d/2*s,8.13,1.12,.42,.47,'Steel')
     m.box(x,(d/2-.22)*s,8.18,1.,.094,.3,'ColdLamp')
 t=catalog('S-11','泽园 · 小球场','sport',611,1064,16.37,50.,36.,3.1,-24,1,'C')
 with Mesh('泽园五人制','sport',t,code='S-11') as m:
  m.box(0,0,-.41,51,34,.43,'CourtGreen')
  for j in range(10):m.tile(12,-13.5+3*j,.036,21.,3,'Pitch'+str(j%2))
  for s in [-1,1]:
   line(m,(1.55,s*15),(22.45,s*15))
   line(m,(12+10.45*s,-15),(12+10.45*s,15))
   m.box(12,s*15,.06,3.5,.05,2,'Line')
  arc(m,12,0,3,n=24)
def arenas():
 with site('S-12','体育健身中心','sport',1146,1676.6,6.33,92.,148.,28.41,0,'2–4','B','西侧大跨四坡顶馆、东翼及南馆') as m:
  pad(m,93,149,'Paver',7)
  hall(m,32.26,0,138.3,19.05,3,4.67,'glass','Arena','flat',90)
  hall(m,-11.72,55.3,66.,17.37,3,4.52,'theatre','Council','flat')
  hall(m,-11.72,-50.34,66.12,40.57,3,4.75,'civic','Council','flat')
  hall(m,-11.72,-52,50,23,1,3.14,'low','Arena','flat',z=14.61)
  x,y=-11.48,20.8
  w=64.6
  hall(m,x,y,w,w,3,5.26,'glass','Deyi','flat')
  m.box(x,y,16.45,62,62,4.62,'Arena')
  m.box(x,y,20.95,64,64,.45,'Cap')
  m.roof(x,y,21.4,63.57,63.57,6.84,'Arena',ridge=0)
  for j in range(4):
   a=90*j
   for k in range(-15,16):
    p=(*at(x,y,a,k*2.02,-31.7),21.44);q=(*at(x,y,a,k*2.02,-abs(k*2.02)),28.29-abs(k*2.02)*.215)
    m.beam(p,q,.08,.08,'Alu')
   m.beam((*at(x,y,a,31.76,-31.76),21.46),(x,y,28.32),.41,.23,'Zinc')
   for t in evenly(-29,29,10):
    m.box(*at(x,y,a,t,-32.51),.11,1.27,1.53,15.93,'Deyi',a)
  portico(m,-11.72,-70.71,25.6,8.43,'体育健身中心',wide=True)
  for i in (-1,1):stair_tower(m,31.97,i*59.,11.36,12.31,18.43,hip=False,mat='Arena')
  m.box(-11.72,-20.12,.1,67.3,15.6,7.56,'Academy')
  m.box(-11.72,-20.12,7.66,68.,16.6,.33,'Arena')
  for q in range(15):m.box(-42+q*4.21,-20.12,8.02,1.87,16.6,.32,'Skyglass')
 with site('S-13','沁园体育馆','sport',1477.8,872.,5.6,43.7,50.,15.76,30,'1–2','B') as m:
  pad(m,43.7,50.,'Concrete')
  hall(m,0,0,44,50,2,5.63,'glass','Arena','flat')
  for s in [-1,1]:
   m.box(s*10.2,0,11.9,19.81,47,1.58,'Zinc')
   m.roof(s*10.2,0,13.48,20.43,48,2.2,'Arena')
  portico(m,0,-25.,14.6,5.7,'体育馆')
def build():
 track(True);track(False);courts();arenas()
 log('sports')

