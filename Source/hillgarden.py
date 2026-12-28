"""Landscape structures. Positions and outer lines are photo estimates.
The path and the two access staircases use the same levels as the ground cache.
"""
from terrain import *
import math
from random import Random
rng=Random(72106)
U=rng.uniform
SAIL=(786.32,898.44)
HP=22.08
TH=23
BRIDGE=[(931.4,868.4),(935,866.2),(939.4,862.3),(943,861.1),(949.8,861.68),(954.1,860.9),(957.8,859.3)]
BAMBOO=[(925.3,999.7),(912,980),(918,955),(922.5,947),(925.6,925.4),(926.4,910),(930,895),(928.84,872),(931.4,868.4),(924.2,852),(920.2,840),(905.6,821.3),(892.2,811.7),(895.6,789.1),(907.2,773),(918,762),(926,752)]
RIDGE=[(794.7,894.1),(806,887.8),(832,885.7),(851,893.4),(871,899),(877.7,894),(882.7,879.3),(898.3,864),(919,864.3),(931.4,868.4)]
def terrace_path(P,levels,w,fade):
 pts=polygon17(P)
 for aa,bb,z0,z1 in zip(pts,pts[1:],levels,levels[1:]):
  s=round(math.dist(aa,bb)/1.2)
  for u in np.linspace(0,1,max(2,s)):
   G.disc(aa[0]*(1-u)+bb[0]*u,aa[1]*(1-u)+bb[1]*u,w,z0*(1-u)+z1*u,fade)
def grade():
 x,y=pos(*SAIL)
 G.clear(*at(x,y,TH,-14.,0),24.,16.5,TH)
 G.clear(*pos(1110.9,1034),38,56)
 G.clear(*pos(1199.8,1170.48),42,33)
 G.disc(x,y,9.3,HP-2.54,5.8)
 G.clear(x,y,23,23,TH)
 # Keep a gentle approach to the bamboo fence on the low side of the ridge.
 terrace_path(BAMBOO,[2.1,2.51,2.71,3.1,3.29,3.55,3.73,3.47,3.58,3.34,3.45,3.74,4.24,4.4,5.14,5.17,5.14],1.96,14.)
 terrace_path(RIDGE,[21.96,21.34,21.,20.04,17.71,16.45,13.24,8.42,4.67,3.58],1.83,8.4)
 G.patch(*pos(958,859.5),4.8,5.2,0,4.125,4.5)
 G.patch(*pos(931.4,868.4),6.1,5.2,0,3.48,3.43)
 G.patch(*pos(767.76,906.15),12,6.4,TH,17.35,5.4)
 for u,v in [(775,898),(766,907),(786,898),(796,891),(947,860),(930,866)]:
  X,Y,_=G.cell(*pos(u,v),9,9);G.morepoints.append(np.column_stack([X.ravel(),Y.ravel()]))
 G.protect(ring(11,0,360,50,x,y))
def paths():
 def path(n,P,w=2.23,l=False):G.road(n,polygon17(P),w,'path',False,l,False)
 path('半霞池 · 竹篱步道',BAMBOO,1.88)
 path('龙脉山 · 白帆东段',RIDGE,2.95)
 path('白帆 · 西侧步道',[(677.5,972.6),(674.9,947),(681.4,934),(697.6,924),(719.5,912.8),(737,903.51),(751.4,896.2),(763.34,896.42),(767.76,906.15)],3.08)
 path('文济楼 · 滨水步道',[(951.8,785.9),(951.35,808),(951.14,841),(951.15,851.3),(957.89,859.05),(962,863.9),(963.8,894.12),(963.7,925),(970.35,931.3),(996,931.21),(1013,938.66)],2.86)
 path('半霞池 · 南岸',[(919.8,955.5),(930.5,967.8),(970,973.6),(1007,971.7),(1019.6,980)],2.29)
 path('活动中心东侧步道',[(817.24,716.45),(811.48,726.82),(810.41,736.82),(814.38,749.58),(823.38,762.44)],3.15)
 # Arcade crossings and forecourts
 G.patch(*pos(1110.6,1032),29.1,50.7,0,2.401,6.02)
 G.patch(*pos(1201.6,1170),24.2,29.5,0,1.356,4.76)
 # Protect the earthen rim at the narrow part of the waterway.
 for xx,yy in smoothline(polygon17([(923,829),(928,844),(932,856),(934.2,869),(939.2,884),(936,898),(928,926)]),1.86):
  G.disc(xx+6.3,yy,5.,1.26,3.18)
 # Explicit landing levels. The drum is at the top of the two stair flights.
 x,y=pos(*SAIL)
 G.clear(*at(x,y,TH,-14.,0),24.,16.5,TH)
 G.clear(*pos(1110.9,1034),38,56)
 G.clear(*pos(1199.8,1170.48),42,33)
 G.disc(x,y,9.38,HP-2.72,3.91)
 for u,z in [(-15.2,17.3),(-12.2,18.34),(-9.87,19.31)]:
  G.patch(*at(x,y,TH,u,0),2.9,8.3,TH,z,2.1)
 G.patch(*at(x,y,TH,9.25,0),4,6.3,TH,HP-.16,3.58)
 G.patch(*pos(957.75,859.5),4.14,4.35,0,4.11,3.62)
 G.patch(*pos(931.4,868.4),4.14,4.62,0,3.49,2.6)
def handchain(m,P):
 for x,y,z in P:
  m.box(x,y,z-.32,.265,.257,1.3,'StoneBorder',TH)
  m.box(x,y,z+.98,.28,.28,.058,'Granite',TH)
  m.pillar(x,y,z+.72,.087,.079,'Steel',8)
 for (x,y,z),(u,v,w) in zip(P,P[1:]):
  pts=[(x*(1-f)+u*f,y*(1-f)+v*f,z*(1-f)+w*f+.81-.203*sin(f*pi))for f in np.linspace(0,1,11)]
  for p,q in zip(pts,pts[1:]):m.rod(p,q,.023,'Steel',5)
def sails():
 loc=catalog('CUL-04','白帆 · 龙脉山','cultural',*SAIL,HP,17.9,17.9,11.76,TH,1,'B','圆形台基、双层风帆与边索。相对高差按照片估计。')
 with Mesh('白帆 · 台阶与覆面挡墙','cultural',loc,code='CUL-04') as m:
  m.pillar(0,0,-4.96,7.38,4.84,'StoneBorder',64,r2=7.12)
  m.pillar(0,0,-.19,7.31,.2,'Granite',64)
  m.pillar(0,0,.01,6.83,.032,'Paver',64)
  m.arc(0,0,.039,4.82,4.98,0,360,.014,'StoneBorder',56)
  # Irregular stone tessellation wrapped around the circular backing wall.
  from scipy.spatial import Voronoi
  rnd=Random(884711);rain=rnd.uniform;length=2*pi*7.17
  pts=[]
  for j in range(-1,9):
   x=rain(-.16,.06)
   while x<length+.32:
    pts.append((x+.19*(j%2),.319+j*.427+rain(-.205,.203)))
    x+=rain(.233,.723)
  vor=Voronoi(pts)
  for ci,(x,y) in enumerate(pts):
   if not .126<y<3.191 or x<3.1 or x>length-3.1:continue
   ids=vor.regions[vor.point_region[ci]]
   if -1 in ids or len(ids)<3:continue
   points=vor.vertices[ids]
   if np.sum(points[:,0]*np.roll(points[:,1],-1)-points[:,1]*np.roll(points[:,0],-1))>0:points=points[::-1]
   r=rain(.086,.205);tint=rnd.choice(['Shore','StoneBorder','Boulder','Boulder','Granite','Granite','Boulder','Earth','Concrete'])
   def at_surf(u,v,rr):
    return (*pol(7.106+.047*v+rr,degrees(u/7.17)),-max(.169,v))
   rings=[]
   for sc,dif in [(.961,-.041),(.92,r*.62),(.738,r*.93)]:
    rings.append([at_surf(x+sc*(a-x),y+sc*(b-y),dif+rain(-.024,.019)) for a,b in points])
   for j in range(len(ids)):
    for ra,rb in zip(rings,rings[1:]):m.face(tint,ra[j-1],ra[j],rb[j],rb[j-1])
    m.face(tint,rings[-1][j-1],rings[-1][j],at_surf(x,y,r*1.09))
  for start,end,n in [(13,106,7),(145,215,6),(254,347,7)]:
   handchain(m,[(*pol(7.11,a),0)for a in evenly(start,end,n)])
  # Central stair below the circular wall, paired stair flanks and two landings.
  for j in range(12):
   m.box(-15.57+j*.412,0,-5.4,.446,8.16,.85+.176*j,'Granite')
   m.box(-15.61+j*.412,0,-4.567+.176*j,.413,8.2,.04,'Paver')
  m.box(-9.61,0,-4.41,2.9,9.4,1.821,'Paver')
  for s in (-1,1):
   handchain(m,[(-15.82+i*1.62,s*4.03,-4.57+i*.644)for i in range(4)])
   handchain(m,[(u,s*9.34,z) for u,z in [(-9.6,-2.46),(-7.6,-1.83),(-5.5,-1.28),(-3.5,-.69),(-1.5,-.12),(1.15,-.006)]])
   for j in range(16):
    a=162-j*4.07 if s>0 else 198+j*4.07
    if s<0:a-=4.46
    top=-2.62+(j+1)*.163
    m.arc(0,0,-4.12,7.038,9.72,a-3.44,a+.96,4.125+top,'Granite',4,top='Paver')
   m.arc(0,0,-3.6,6.84,9.78,70*s-27,70*s+29,3.61,'Paver',30)
   m.arc(0,0,-3.57,6.94,9.5,171 if s<0 else 146,214 if s<0 else 181,.98,'Paver',24)
   instance('palm',-11.2,8.83*s,-3.45,6.48,None,'plants/白帆',loc)
   for t in range(6):
    x=-14.47+t*1.36;y=(6.2+.15*t)*s
    instance('topiary',x,y,-4.34+t*.266,U(.53,.91),None,'plants/白帆',loc)
  m.box(8.12,0,-2.14,2.43,3.45,2.15,'Paver')
  for a in [38,73,129,230,282,336]:
   m.pillar(*pol(6.81,a),.038,.122,.06,'Bulb',12)
   lamp('白帆 · 上照',*pol(6.72,a),.22,48,(.66,.78,1),.35,(-cos(radians(a)),-sin(radians(a)),.78),1.6,loc)
 with Mesh('白帆 · 张拉膜、拉索与连接件','cultural',loc,code='CUL-04') as m:
  m.pillar(.81,0,0,.21,11.54,'Snow',16,.066)
  m.pillar(.81,0,0,.365,.74,'Granite',12)
  for z in [3.34,5.27,7.74,10.71,11.43]:m.pillar(.81,0,z,.16,.088,'Nickel',12)
  # The luff meets the mast, the curved outer edge meets a low corner.
  for side,hi in [(-1,10.72),(1,7.24)]:
   def point(t,u):
    lo=2.621+.94*(1-u)**1.48-.31*sin(pi*u)
    width=.14+(.155+5.24*u)*t**1.68+.32*sin(pi*t)
    vx=.81+(.308*u-4.31)*t**1.61+1.29*sin(pi*u)*t+.136*sin(pi*t)
    y=side*(width+.17*sin(pi*t)*sin(pi*u))
    z=hi+(lo-hi)*t-.59*u*sin(pi*t)
    return (vx,y,z)
   nu,nv=30,18
   grid=[[point(i/nu,j/nv) for j in range(nv+1)] for i in range(nu+1)]
   p0=len(m.v);m.v.append(grid[0][0])
   m.v.extend(p for row in grid[1:] for p in row)
   for j in range(nv):
    ids=[p0,p0+1+j,p0+2+j];m.idx('Canvas',*(ids if side<0 else ids[::-1]))
   for i in range(1,nu):
    for j in range(nv):
     k=p0+1+(i-1)*(nv+1)+j
     ids=[k,k+nv+1,k+nv+2,k+1];m.idx('Canvas',*(ids if side<0 else ids[::-1]))
   for arr in ([q[0] for q in grid],[q[-1]for q in grid],grid[-1]):
    for p,q in zip(arr,arr[1:]):m.rod(p,q,.018,'Cap',5)
   for j in [6,12]:
    for k in range(2,nu):m.rod(grid[k][j],grid[k+1][j],.007,'Snow',4)
   p=grid[-1][-1];mast=(.81,0,10.73)
   m.rod(p,mast,.015,'Nickel',5)
   m.rod((p[0]-.38,p[1]+side*.33,.035),p,.064,'Lime',8)
   m.rod(grid[-1][0],(.81,side*.15,4.51),.049,'Silver',8)
   m.orb(*p,.112,.11,.118,'Silver',8,4)
   lamp('白帆 · 内灯',.38,side*1.42,1.962,106,(.76,.81,1),.75,(-.28,0,1),1.82,loc)
  def canopy(t,v):
   amp=.449*sin(pi*t)
   return (-3.827+8.09*t+(.547-amp)*abs(v),v*(5.41-1.12*sin(pi*t)),2.33+.956*(1-v*v)+.436*sin(pi*t)-.57*v*v*sin(pi*t))
  for j in range(24):
   for k in range(20):
    m.face('Canvas',canopy(j/24,k/10-1),canopy((j+1)/24,k/10-1),canopy((j+1)/24,(k+1)/10-1),canopy(j/24,(k+1)/10-1))
  for s in [-1,1]:
   pe=canopy(1.,s)
   m.rod((pe[0]-.41,pe[1]*.923,.041),pe,.057,'Silver',8)
   m.rod(pe,(.81,0,8.13),.016,'Nickel',6)
   for xx,yy,scale,typ in [(-9.8,10.6,12.71,'tree_A'),(-14.81,10.26,11.84,'tree_B'),(-5.71,11.35,9.75,'tree_A'),(-16.66,8.86,7.43,'tree_B')]:
    x,y=at(*loc[:2],loc[3],xx,yy*s)
    instance(typ,x,y,G.sample(x,y)-.126,scale,U(0,360),'plants/白帆')
   lamp('白帆 · 暖树灯',-11.51,s*9.28,-1.53,527,(1,.663,.181),.46,(0,s*.294,1),1.75,loc)
   lamp('白帆 · 台阶',-15.37,s*4.16,-3.44,59,(.96,.81,.52),.27,(.77,-s*.71,-.48),1.084,loc)
  for s in [-1,1]:
   lamp('白帆 · 石壁补光',-12.43,s*4.24,-1.63,94,(.53,.72,1),.64,(1,-.45*s,0),2.08,loc)
   lamp('白帆 · 侧树',-9.24,s*4.22,.15,166,(1,.74,.31),.85,(-.25,s,.81),2.33,loc)
   lamp('白帆 · 索膜',-6.52,s*.99,1.16,169,(.71,.83,1),.55,(.71,-s*.21,1.),2.21,loc)
  m.orb(.81,0,11.59,.113,.113,.12,'Bulb',9,5)
  blocker('CUL-04',.81,0,0,.54,.54,11.6,parent=loc)

def waterside():
 catalog('W-04','半霞池 · 曲桥','water',944,861.9,3.56,28.1,2.66,1.56,15,1,'B','依影像岸线弯曲，两岸标高拟合。')
 P=smoothline(polygon17(BRIDGE),.62)
 T=np.gradient(P,axis=0)
 N=T[:,::-1]*[-1,1]/np.linalg.norm(T,axis=1)[:,None]
 u=np.linspace(0,1,len(P));z=3.565+.632*u+np.sin(pi*u)*.419
 with Mesh('半霞池 · 石梁曲桥、桥栏和小灯','water',code='W-04') as m:
  for j in range(len(P)-1):
   a=(*P[j],z[j]-.186);b=(*P[j+1],z[j+1]-.186)
   m.beam(a,b,2.66,.369,'Concrete')
   pt=lambda i,w,h:(*(P[i]+N[i]*w),z[i]+h)
   for k in [-1,1]:
    m.face('Granite',pt(j,1.334*k,.014),pt(j+1,1.334*k,.014),pt(j+1,0,.014),pt(j,0,.014)) if k<0 else m.face('Granite',pt(j,0,.014),pt(j+1,0,.014),pt(j+1,1.334*k,.014),pt(j,1.334*k,.014))
    m.beam(pt(j,k*1.217,.066),pt(j+1,k*1.217,.066),.219,.121,'Deyi')
    m.beam(pt(j,k*1.217,1.065),pt(j+1,k*1.217,1.065),.129,.132,'Deyi')
    for h in [.33,.74]:m.beam(pt(j,k*1.217,h),pt(j+1,k*1.217,h),.071,.082,'Edge')
    if j%3==0:
     m.pillar(*pt(j,k*1.217,.084),.135,1.065,'Deyi',8)
     m.orb(*pt(j,k*1.217,1.179),.124,.124,.163,'Lime',9,5)
     if not j%9:
      m.pillar(*pt(j,k*1.217,.19),.157,.11,'Ribbon',8)
      if k>0:lamp('曲桥 · 灯',*pt(j,k*1.11,.56),8,r=.27)
    if j%9==3:
     m.pillar(*pt(j,k*.91,-4.71),.26,4.51,'StoneBorder',9)
     m.pillar(*pt(j,k*.91,-.87),.24,.51,'Concrete',9,.54)
 # Lower stone revetment on the built bank.
  for A,B in [((951.08,799),(951.08,852)),((951.08,852),(960.16,864)),((960.16,864),(963.39,924.7)),((963.39,924.7),(972,930.6)),((972,930.6),(1007.4,930.85))]:
   X,Y=pos(*A);R,S=pos(*B);n=round(hypot(R-X,S-Y)/1.28)
   points=[(X+t*(R-X),Y+t*(S-Y))for t in np.linspace(0,1,n+1)]
   for p,q in zip(points,points[1:]):
    z1=G.sample(*p)+.031;z2=G.sample(*q)+.031
    m.face('Concrete',(*p,.37),(*q,.37),(*q,z2),(*p,z1))
    m.beam((*p,z1),(*q,z2),.45,.084,'Granite')
 G.protect(list(LineString(P).buffer(2.4).exterior.coords))
 road=next(r for r in G.roads if r['name']=='半霞池 · 竹篱步道')
 with Mesh('竹篱步道 · 剖竹片交叉编织','site/慢行系统') as m:
  for s in [-1,1]:
   p=road['p']+road['normal']*1.11*s
   for i,(A,B) in enumerate(zip(p,p[1:])):
    if np.linalg.norm(A-P[0])<3.58:continue
    az=G.sample(*A);bz=G.sample(*B)
    m.rod((*A,az-.34),(*A,az+1.19),.061,'Bamboo',7,.056,True)
    for h in [.23,.93]:
     m.rod((*A,az+h),(*B,bz+h),.036,'PalmTrunk',6)
    for j in range(5):
     a=j/5;b=(j+1)/5;X=A*(1-a)+B*a;Y=A*(1-b)+B*b
     c=az*(1-a)+bz*a;d=az*(1-b)+bz*b
     for z0,z1 in [(.131,1.08),(1.08,.132)]:
      m.rod((*X,c+z0),(*Y,d+z1),.021,'Bamboo',5,.017,True)
    if i%13==0:
     m.pillar(*A,az+.941,.089,.166,'Lantern',8)
     m.pillar(*A,az+1.102,.131,.071,'Steel',8,.064)
     if s>0:lamp('竹篱 · 步灯',*A,az+1.08,9,r=.21)
 shore=next(p for n,p,z,mat in G.LAKES if n.startswith('半霞池'))
 for i,(x,y) in enumerate(shore):
  u,v=pix(x,y)
  if 921<u<966 and 852<v<876:continue
  if ((u>949 and v<860) or (u>960 and 860<v<928) or (v<934 and u>966)):continue
  for j in range(rng.randint(2,7)):
   X=x+U(-1.288,1.288);Y=y+U(-1.33,1.33);h=G.sample(X,Y)
   if 1.44<h<2.68:instance(rng.choice(['reed','reed','rush']),X,Y,h-.071,U(.91,1.76),None,'plants/半霞池')
  if i%5==0:
   for trial in range(12):
    X=x+U(-6.1,6.1);Y=y+U(-6.1,6.1);h=G.sample(X,Y)
    if not (2.42<h<5.35 and G.isfree(X,Y,1.45)):continue
    instance(rng.choice(['conifer','wood9','willow','wood7']),X,Y,h-.23,U(7.56,13.51),None,'plants/半霞池')
    break
def build():
 st=random.getstate(); random.seed(6081)
 sails();G.avail=road_sdf(G.mask);waterside()
 random.setstate(st)
 log('ridge gardens')

