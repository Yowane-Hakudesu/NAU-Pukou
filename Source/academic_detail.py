"""Specific street elevations of the paired Jinghui and Jingxiu teaching groups."""
from architecture import *
def linkdeck(m,x,y,z,w,a):
 for level in [4.48,8.83]:
  m.box(x,y,level+z,w,2.9,.246,'Concrete',a)
  for t in [-1,1]:
   m.box(*at(x,y,a,0,t*1.37),level+z+.233,w,.142,.677,'Zinc',a)
   m.box(*at(x,y,a,0,t*1.38),level+z+1.231,w,.084,.084,'Steel',a)
   for i in evenly(-w/2+.14,w/2-.14,max(2,round(w/1.23))):
    m.box(*at(x,y,a,i,t*1.38),level+z+.807,.042,.064,.42,'Steel',a)
 m.box(x,y,12.62+z,w,3.51,.23,'Zinc',a)
 for t in [-1,1]:
  for u in evenly(-w/2+.13,w/2-.13,max(2,round(w/4.52))):
   m.pillar(*at(x,y,a,u,t*1.27),4.73+z,.119,7.9,'Alu',8)
def centre(m,jn):
 # Real opening beneath the connecting block, with two flanking rooms.
 a=0 if jn else -90
 d=17.58 if jn else 22.57
 w=23.27 if jn else 24.48
 f=4.38
 def bx(x,y,z,W,D,H,mat):
  m.box(*rot(x,y,a),z,W,D,H,mat,a)
 for s in [-1,1]:
  X=s*(w*.5-2.81)
  envelope(m,*rot(X,0,a),0,5.62,d,8.83,'Academy',a)
  if jn or s<0:
   for x in [X-1.2,X+1.2]:
    for z in [1.,5.21]:
     plane(m,*rot(x,-d*.5-.09,a),z,1.43,2.55,window(),a)
  x=s*(w/2-5.38)
  for v in [-d*.5+.44,d*.5-.44]:
   bx(x,v,.01,.98,1.23,12.69,'Deyi')
   bx(x,v,.01,1.18,1.34,.53,'Granite')
  for x in [s*(w/2-.37),s*.263*w]:
   for y in [-d*.5+.32,d*.5-.32]:
    bx(x,y,8.81,.54,.63,4.1,'Lime')
 bx(0,0,4.3,w+.13,d+.131,.29,'Deyi')
 bx(0,0,8.68,w+.52,d+.363,.38,'Academy')
 for flip in (0,180):
  b=a+flip
  bx(0,(-1 if not flip else 1)*(d/2-2.16),4.59,w-10.78,.26,4.14,'Interior')
  for j in range(7):
   x=(j-3)*1.69
   for z in [4.62,9.07]:
    plane(m,*rot(x,-d*.5+1.98,b),z,1.64,3.39,window(),b)
    m.box(*rot(x,-d*.5+1.856,b),z+2.45,1.69,.09,.071,'Silver',b)
  m.box(*rot(0,-d*.5-.091,b),4.51,11.69,.317,2.45,'Lime',b)
  label('竞慧楼' if jn else '竞秀楼',*rot(0,-d*.5-.281,b),5.72,1.98,'Ink',b,parent=m.frame,script=True,group='class',stretch=1.18)
  for j in range(-2,3):
   m.box(*rot(j*2.42,-d*.5+.28,b),9.02,.248,.58,3.96,'Cap',b)
  m.box(*rot(0,-d*.5+.27,b),9.06,w-.23,.45,.92,'Edge',b)
  m.box(*rot(0,-d*.5+.27,b),10.32,w-.2,.081,.068,'Silver',b)
  m.box(*rot(0,-d*.5+.26,b),4.12,w+.46,1.28,.256,'Edge',b)
 for f1 in (-1,1):
  for x in [-4,-2,0,2,4]:
   bx(x,4.3*f1,4.183,.42,.86,.127,'Ceiling')
  linkdeck(m,*rot(f1*(w/2+1.8),0,a),0,4.4,a)
  lamp('教学中厅 · 筒灯',*rot(f1*2.21,0,a),3.93,135,(1,.72,.41),.53,(0,0,-1),2.71,m.frame)
 cornice(m,0,0,13.11,w,d,a,'hip',1.31,2.48 if jn else 2.12)
 if jn:
  bx(0,-18.24,-.76,28.9,18.51,.801,'Paver')
  bx(0,-32.09,-.92,28.1,16.55,.97,'Paver')
  bx(0,-43.22,-1.29,22.2,7.62,1.334,'Paver')
  # Recessed lawn and scholar's stone
  m.arc(0,-21.3,.044,3.02,3.33,0,360,.19,'Granite',35)
  m.pillar(0,-21.3,.045,3.07,.153,'Grass',33)
  for x,y,z,r,h in [(-1.03,-.82,.98,1.08,1.02),(.61,-.16,1.42,1.08,1.56),(-.45,.58,2.1,.88,2.16),(-.12,-1.11,1.59,.86,1.57)]:
   m.orb(x,y-21.3,z,r,r*.76,h,'Boulder',8,7,.19)
  blocker('T-14-stone',0,-21.3,.04,4.12,3.97,3.81,parent=m.frame)
 else:
  bx(0,-20.61,-.49,30.3,17.9,.51,'Paver')
  bx(0,-22.8,.021,10.4,12.14,.067,'Clover')
  for u,v,h,w in [(-2,2,3.4,1.44),(.1,-1.35,4.69,1.6),(1,-1.7,2.9,1.29),(-.94,1.67,3.11,1.28),(2.,.75,1.41,.85)]:
   m.orb(*rot(u,-22.6+v,a),h*.4,w,w*.83,h*.57,'Boulder',8,7,.22)
  instance('tree_B',*rot(-3.39,-23.7,a),.041,7.8,0,'plants/教学前庭',m.frame)
  for t in range(15):
   instance('brush0',*rot(rr.uniform(-3.99,4.06),rr.uniform(-28.1,-24),a),.056,rr.uniform(.8,1.86),None,'plants/教学前庭',m.frame)
  blocker('T-13-stone',*rot(0,-22.6,a),0,7.2,6.1,4.1,a,m.frame)
def hui(m,mirror):
 # Inward-facing tall stair shafts with diamond relief, and a stack of recessed, columned loggias.
 d=1 if mirror>0 else -1
 for s in (-1,1):
  y=15.84*s
  hall(m,0,y,39.47,14.79,4,4.19,'school','Academy','steep')
  x=23.32*d
  stair_tower(m,x,s*17.14,6.63,10.34,19.83,mat='Deyi')
  if s<0:
   for j in range(9):
    x1=d*(j-4)*4.34
    if j%2==0:m.box(x1,-23.4,.4,.61,1.46,12.53,'Lime')
   for level in [4.44,8.61,12.84]:m.box(0,-23.84,level,38.68,1.32,.27,'Lime')
   for X in [-14.14,0,14.14,23.21*d]:
    m.box(X,-24.65,.097,.25,.28,.2,'Steel')
    lamp('竞慧 · 洗墙灯',X,-25.78,.42,243,(1.,.63,.27),.34,(0,.35,1.),1.83,m.frame)
  for k in [-1,1]:
   m.box(d*22.53,y+5.14*k,.02,.71,1.24,12.84,'Deyi')
  for z in [4.45,8.61,12.82]:
   m.box(d*22.34,y,z,5.13,13.6,.33,'Concrete')
 hall(m,d*-22.37,0,24.1,11.7,4,4.64,'civic','Deyi','hip',-90*d)
 stair_tower(m,-d*23.54,3,8.41,12.11,21.88,hip=True,crest=False)
 hall(m,d*20.26,.1,22.38,7.41,3,4.26,'school','Deyi','flat',90*d)
 for z in [4.51,8.87,12.79]:
  m.box(25.49*d,0,z,3.81,21.32,.28,'Cap')
  for i in range(7 if z<5 else 0):
   m.box(26.94*d,3.35*(i-3),.093,.66,.7,12.98,'Deyi')
  if z<12:m.box(d*26.94,0,z+.21,.08,20.34,.89,'Zinc')
 m.box(0,0,.02,14.21,10.41,.21,'Edge');m.box(0,0,.24,13.91,10.11,.035,'Clover')
 instance('garden',1.91,-1.08,.22,8.1,parent=m.frame)
