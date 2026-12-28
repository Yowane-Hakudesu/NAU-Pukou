"""Runyuan grandstand from the track photographs, 08 and 13.
Seat spacing and the truss sections are model assumptions.
"""
from geom import *
from architecture import plate
def chair():
 with Mesh('skySeat','proto') as m:
  m.box(0.,.018,.01,.372,.17,.192,'Zinc')
  m.box(0,0,.161,.481,.394,.083,'SeatBlue')
  for s in (-1,1):
   m.beam((s*.218,-.18,.223),(s*.218,.172,.273),.051,.062,'SeatBlue')
  for i in range(4):
   v=i/4;u=(i+1)/4
   z=.225+.279*v
   m.box(0,.178+.081*v,z,.486-.034*v*v,.069,.076,'SeatBlue')
  m.beam((-.221,.259,.495),(.221,.259,.495),.047,.048,'SeatBlue')
  m.box(0,.188,.435,.116,.009,.042,'Cap')
def lattice(m,p,N,del1=.352,del2=.762):
 # A longitudinal triangular space frame, two top tubes and a third lower chord.
 def rail(t,n):
  x,y,z=p(t)
  if n==0:return x,y,z-del2
  return x+n*del1,y,z
 for i in range(N):
  a=i/N;b=(i+1)/N
  for side in [-1,1]:
   m.rod(rail(a,side),rail(b,side),.071,'Snow',7)
   m.rod(rail(a,side),rail((a+b)/2,0),.039,'Snow',6)
   m.rod(rail(b,side),rail((a+b)/2,0),.039,'Snow',6)
  m.rod(rail(a,1),rail(a,-1),.035,'Silver',6)
  m.rod(rail(a,0),rail(b,0),.084,'Snow',7)
 m.rod(rail(1,1),rail(1,-1),.038,'Silver',6)
def canopy(m,f):
 # Gently swelled fabric bays, supported at their rear edge. The front arch is open web.
 W=24.7
 def height(x):return 1.-(x/W)**2
 def top(x,t):
  q=height(x)
  return (x,5.687-(16.127+2.894*q)*t,9.718+5.914*q+1.297*t+1.137*sin(t*pi))
 stations=evenly(-W,W,6)
 for i,x in enumerate(stations):
  head=top(x,0)
  m.pillar(x,5.711,7.159,.922,1.217,'Academy',16)
  m.pillar(x,5.711,8.374,.95,.139,'Deyi',16)
  m.rod((x,5.694,8.453),head,.241,'Snow',11,.192)
  lattice(m,lambda t:top(x,t),14)
  for s in [-1,1]:
   m.rod((x,5.693,8.37),top(x+s*1.25,.161),.129,'Snow',7,.103)
   m.rod((x,5.693,8.37),top(x+s*.398,.488),.151,'Snow',7,.111)
  if i in (0,6):
   m.rod(top(x,.034),top(x,.518),.116,'Alu',7)
  else:
   z=19.14-.00398*x*x
   m.rod((x,5.68,14.69-5.69*(x/W)**2),(x,5.675,z),.129,'Snow',9,.075)
   m.pillar(x,5.675,z-.17,.109,.198,'Alu',9)
   for s in [-1,1]:
    m.rod((x,5.672,z-.143),top(x+s*2.988,.984),.024,'Alu',5)
    m.rod((x,5.672,z-.151),top(x+s*6.149,.381),.028,'Alu',5)
   if 1<i<6:
    dx=stations[i-1]
    m.rod((x,5.687,z-.067),(dx,5.687,19.073-.00398*dx*dx),.035,'Alu',6)
  if i<6:
   x1=stations[i+1]
   def pt(u,v):
    X,Y,Z=top(x+(x1-x)*u,v)
    return (X,Y,Z+.08+sin(pi*u)*(.098-.435*sin(pi*v)**1.5))
   for p in range(9):
    for j in range(16):
     u=p/9;v=j/16
     m.face('Canvas',pt(u,v),pt(u,v+1/16),pt(u+1/9,v+1/16),pt(u+1/9,v))
   for k in (0.,.34,.675):
    pts=[pt(j/10,k) for j in range(11)]
    for aa,bb in zip(pts,pts[1:]):m.rod(aa,bb,.063,'Snow',6)
   q=top(x,.716)
   m.box(q[0],q[1],q[2]-.982,1.184,.572,.211,'GreyParcel')
   m.box(q[0],q[1],q[2]-.998,1.121,.523,.038,'ColdLamp')
   if i in [1,3,5]:
    lamp('润园 · 看台顶灯',q[0],q[1],q[2]-1.061,461,(.934,.982,1.),.443,(0,.24,-1),1.75,f)
 def rail(s,n):
  p=top(s,1)
  return (p[0],p[1]+n*.376,p[2]-(.872 if n==0 else .025))
 T=evenly(-W,W,42)
 for a,b in zip(T,T[1:]):
  for n in (-1,0,1):m.rod(rail(a,n),rail(b,n),.077,'Snow',8)
  for n in (-1,1):
   m.rod(rail(a,n),rail(.5*(a+b),0),.039,'Snow',5)
   m.rod(rail(b,n),rail(.5*(a+b),0),.039,'Snow',5)
  m.rod(rail(a,-1),rail(a,1),.046,'Silver',6)
def build(t,code):
 chair()
 f=frame(None,57.62,.86,0,-90,t)
 with Mesh('润园 · 蓝座看台与张弦钢架','sport',f,code=code) as m:
  m.box(0,2.178,-.468,131.016,7.778,3.686,'Refec')
  m.box(0,-.361,3.163,131.46,14.085,.419,'Lime')
  m.box(0,-6.998,3.116,131.51,.76,.587,'Academy')
  # Ground-level alternating open bays and classrooms.
  for j in range(22):
   x=(j-10.5)*5.94
   w=5.765
   m.box(x,-1.831,.073,w,.109,2.773,'LightWall')
   m.box(x,-1.961,.566,w-.773,.151,1.903,'RoomPale' if j%3==1 else 'RoomWarm')
   m.box(x,-4.228,.011,w+.234,5.064,.064,'Paver')
   for k in range(5):m.box(x+(k-2)*.92,-2.077,.567,.041,.092,1.951,'Steel')
   m.box(x,-2.067,2.01,w-.717,.137,.056,'Steel')
   for h in (0.71,1.528,2.311):m.box(x,-2.089,h,w-.866,.106,.039,'Alu')
   m.box(x,-4.482,3.039,1.432,.313,.129,'ColdLamp')
   if j%2==0:
    lamp('润园 · 看台下层',x,-4.191,2.91,223,(1.,.854,.679),.56,(0,-.28,-1),1.148,f)
   if j in (0,5,10,16,21):m.box(x,-1.989,.237,2.371,.247,2.491,'RoomDark')
  for x in evenly(-65.31,65.31,22):m.box(x,-5.746,-.17,.764,2.181,3.365,'Lime')
  # Seating is broken at each aisle, with half-step stair treads.
  blocks=[(-56.22,16.471),(-38.088,16.85),(-20.031,16.797),(0.,18.64),(20.031,16.797),(38.088,16.85),(56.22,16.471)]
  for i,(cx,w) in enumerate(blocks):
   for k in range(4 if i==3 else 10):
    y=-4.641+k*.889;z=3.621+k*.399
    m.box(cx,y,3.26,w,.921,z-3.26,'Concrete')
    N=round(w/.539)-1
    for l in range(N):instance('skySeat',cx+.542*(l-(N-1)*.5),y,z,1.,0,'sport/润园看台座席',f)
   for x in [cx-w*.5,cx+w*.5]:m.box(x,3.723,6.148,.306,1.197,1.42,'MusicStone')
   if i<6:
    xx=cx+w/2;X=blocks[i+1][0]-blocks[i+1][1]/2
    for j in range(20):
     v=-4.877+j*.4445;z=3.587+j*.1995
     m.box(.5*(xx+X),v,3.346,X-xx,.461,z-3.346,'Terracotta' if i in (2,3) else 'Paver')
    for x in (xx+.092,X-.092):
     for j in (0,4,8,12,16,19):
      y=-4.887+j*.4445
      m.pillar(x,y,3.455+j*.1995,.026,1.021,'Nickel',6)
     m.rod((x,-4.9,4.443),(x,3.565,8.251),.037,'Alu',6)
  m.box(0,4.778,3.578,131.212,.628,4.544,'Academy')
  for z in [4.109,4.572]:m.box(0,-6.069,z,131.197,.04,.041,'Steel')
  for x in evenly(-65.533,65.533,77):m.pillar(x,-6.07,3.586,.026,1.003,'Nickel',5)
  for x in (-65.26,-56.81,-48.14,-39.08,-30.371,30.371,39.08,48.14,56.81,65.26):m.box(x,4.59,6.62,1.45,1.51,1.99,'Academy')
  # The press box sits behind four front rows. Its roof is an open balcony.
  m.box(0.,1.613,3.49,19.082,5.795,4.535,'Zinc')
  m.box(0.,-1.302,5.315,18.764,.115,2.104,'RoomBlue')
  for x in evenly(-9.31,9.31,16):m.box(x,-1.399,5.24,.073,.097,2.308,'Alu')
  m.box(0,1.552,7.652,19.63,6.371,.324,'Cap')
  for x in evenly(-9.678,9.678,18):m.pillar(x,-1.521,7.953,.033,1.022,'Nickel',8)
  for z in (8.162,8.469,8.916):m.box(0,-1.51,z,19.438,.093,.051,'Alu')
  m.box(29.481,-6.378,3.189,19.032,.234,.742,'LabelRed')
  label('南京审计大学  ·  润园体育场',29.481,-6.51,3.575,.461,'Canvas',parent=f,group='sport',stretch=1.362)
  blocker(code+' stand',0.,-.394,.0,131.39,12.864,8.121,0.,f)
  canopy(m,f)
 for s in (-1,1):
  with Mesh('田径场 · 球员席','sport',f,code=code)as m:
   x=s*15.45;y=-8.047
   for k in range(9):
    u=x+(k-4)*1.02
    m.rod((u,y+.524,.066),(u,y+.526,1.751),.038,'Alu',6)
    m.rod((u,y+.526,1.751),(u,y-.726,2.122),.037,'Alu',6)
    m.rod((u,y-.726,2.122),(u,y-.888,2.07),.038,'Silver',6)
    instance('skySeat',u,y,.071,1.,0,'sport/润园看台座席',f)
   m.box(x,y+.57,.092,8.178,.065,1.687,'ParcelBlue')
   m.face('Seat',(x-4.14,y+.568,1.783),(x-4.14,y-.781,2.15),(x+4.14,y-.781,2.15),(x+4.14,y+.568,1.783))
def field_extra(m,t):
 # Thin, worn warm-up strip and an offset straightaway at the western edge.
 m.box(-46.823,0,.021,1.817,86.813,.018,'Pitch1')
 for i in range(8):
  u=-36.506-(i+.5)*1.22
  # Painted numbers parallel to the finish line.
  for j in 'abcdefg':
   if j not in ['bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg'][i]:continue
   a,b={'a':((-.23,.38),(.23,.38)),'b':((.23,.38),(.23,0)),'c':((.23,0),(.23,-.38)),'d':((-.23,-.38),(.23,-.38)),'e':((-.23,-.38),(-.23,0)),'f':((-.23,0),(-.23,.38)),'g':((-.23,0),(.23,0))}[j]
   m.beam((u+a[0],-39.21+a[1],.031),(u+b[0],-39.21+b[1],.031),.066,.009,'Line')

