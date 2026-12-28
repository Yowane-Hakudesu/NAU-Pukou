"""Low/mid-distance figure kit for scale. Fictional adults with fabricated faces.
The promenade references guide clothing, luggage and silhouettes only.
"""
from geom import *
import fabric
def form(m,profiles,mat,n=12,wave=.026):
 # Each elliptical section stores centre, elevation and two radii.
 off=len(m.v)
 for j,(x,y,z,a,b) in enumerate(profiles):
  for i in range(n):
   v=2*pi*i/n;f=1+wave*(sin(5*v+.8*j)+.67*cos(3*v+j))
   m.v.append((x+a*cos(v)*f,y+b*sin(v)*f,z))
  if j:
   for i in range(n):
    f=off+(j-1)*n+i;g=off+(j-1)*n+(i+1)%n
    m.idx(mat,f,g,g+n,f+n)
 m.idx(mat,*range(off+n-1,off-1,-1));i=off+n*(len(profiles)-1)
 m.idx(mat,*range(i,i+n))
def bag(m,x,y,z,ma):
 # small four-caster suitcase, fluted shell and dark rubber edge
 for j in [-1,1]:
  for k in [-1,1]:m.orb(x+j*.157,y+k*.101,.041,.028,.026,.039,'Tyre',8,5)
 m.box(x,y,.076,.376,.237,.53,ma)
 for j in [-1,1]:
  m.box(x+.187*j,y,.092,.018,.232,.499,'Silver')
  m.box(x,y+.114*j,.079,.365,.011,.533,ma)
  for k in range(7):m.box(x+(k-3)*.047,y+.123*j,.086,.013,.009,.509,'Silver' if ma=='Ink' else 'Edge')
 m.box(x,y,.595,.381,.233,.017,'Silver')
 for k in [-1,1]:m.pillar(x+k*.063,y+.023,.602,.009,z-.61,'Alu',8)
 m.box(x,y+.023,z-.013,.145,.023,.023,'Tyre')
def person(i):
 coat=['Cloth','Ink','Lime','Snow','PaleGreen','Black','Sienna','Sand','LightWall','Black','Screen','CarWhite','Cloth','Drape','ChairCream','BlueSign'][i]
 legs=['Black','Jeans','Ink','Sand','PearlCloth','Jeans','Ink','Cloth','Black','Earth','Ink','Cloth','Khaki','Jeans','Black','Jeans'][i]
 pack=['Twig','Ink','Siding','Ink','Sand','Cloth','Black','LightWall','Snow','Ink','Sand','CarRed','BerryBag','Ink','Black','Ink'][i]
 stride=[.184,.247,-.12,.031,.197,-.242,.054,-.177,.259,-.199,.124,-.032,-.078,.194,.182,-.203][i]
 hair=i in (2,4,7,10,11,14);short=i in (2,3,4,5,9)
 backpack=i in (0,1,2,4,5,7,8,9,10,12,13,15)
 with Mesh('walker'+str(i),'proto',smooth=True) as m:
  for s in (-1,1):
   x=stride*s;z=.074+.069*(x<-.2);y=s*.093
   knee=x*.478+.036+.032*(x<-.15)
   form(m,[(x,y,z-.017,.056,.051),(x+.002,y,z+.045,.067,.062),(x*.971,y,z+.084,.063,.061),(x*.691,y,.337,.079,.068),(knee-.019,y,.461,.073,.068),(knee+.004,y,.488,.081,.071),(knee*.623,y,.647,.095,.083),(knee*.243,y,.809,.105,.092),(0,y,.921,.102,.094)],legs,11,.033)
   shoe='Snow' if i%3 or i==0 else 'Black'
   fabric.shoe(m,s,x,y,z,shoe)
   # Preserve natural contralateral swing. Right hand can carry luggage.
   shoulder=(.034,.174*s,1.352)
   elbow=(.021-x*.494,.217*s,1.113)
   hand=(.041-x*.84,.23*s,.889+abs(x)*.121)
   if i in (8,9) and s==-1:
    hand=(.368 if i==8 else -.293,-.291,.962)
    elbow=(.103 if i==8 else -.202,-.242,1.119)
    bag(m,hand[0],hand[1]-.024,hand[2],'Canvas' if i==8 else 'Ink')
   if i in (4,14,15) and s==1:
    hand=(.195,.193,1.268);elbow=(-.027,.254,1.093)
   if i in (11,12):
    hand=(.32,.043*s,1.186);elbow=(.071,.218*s,1.069)
   fabric.sleeve(m,i,s,x,shoulder,elbow,hand,short,coat)
  form(m,[(-.009,0,.81,.109,.168),(-.021,0,.846,.124,.177),(-.004,0,.942,.118,.166)],legs)
  w=1.041 if i in (0,1,8,9) else .949
  form(m,[(-.014,0,.864,.134,.201*w),(-.019,0,.903,.139,.197*w),(-.016,0,.941,.136,.194*w),(0,0,.985,.129,.174*w),(.004,0,1.038,.126,.172*w),(.009,0,1.11,.129,.182*w),(.022,0,1.233,.131,.197*w),(.027,0,1.318,.122,.205*w),(.035,0,1.381,.101,.187*w),(.031,0,1.426,.077,.093)],coat,16,.026)
  if not short:
   m.beam((.132,0,.911),(.165,0,1.294),.013,.013,'Cloth')
   m.beam((.165,0,1.294),(.109,0,1.42),.013,.013,'Cloth')
  m.pillar(.054,0,1.399,.059,.139,'Skin',10,.056)
  m.pillar(.049,0,1.407,.082,.047,coat,12,.068)
  fabric.collar(m,i,coat,form)
  Q=len(m.v)
  # Head, subtle profile, ears, layered hair, ponytail on a few silhouettes.
  form(m,[(.122,0,1.49,.028,.037),(.091,0,1.506,.074,.058),(.071,0,1.559,.094,.077),(.059,0,1.617,.103,.082),(.056,0,1.674,.098,.074),(.05,0,1.704,.067,.058)],'Skin',16,.003)
  form(m,[(.154,0,1.559,.017,.017),(.159,0,1.568,.021,.016),(.157,0,1.608,.008,.007)],'Skin',8,.002)
  for s in (-1,1):
   m.orb(.034,.079*s,1.572,.015,.013,.027,'Skin',7,4)
   m.orb(.152,.036*s,1.605,.005,.015,.0052,'Twig',6,4)
   m.rod((.148,s*.056,1.62),(.161,s*.024,1.619),.003,'Hair',4)
  form(m,[(-.013,0,1.531,.037,.064),(.009,0,1.573,.061,.081),(.018,0,1.632,.079,.09),(.051,0,1.653,.124,.096),(.042,0,1.698,.102,.087),(.052,0,1.73,.071,.059),(.061,0,1.744,.024,.021)],'Hair',15,.034)
  if hair:
   m.orb(-.064,0,1.636,.063,.07,.058,'Hair',8,6)
   m.rod((-.074,0,1.644),(-.118,.007,1.38),.041,'Hair',8,.028)
  fabric.details(m,i,hair)
  # Neck movement while walking and reading.
  down=22 if i in (11,12) else [5,7,2,6,9,8,4,6,3,10,9,20,20,5,13,6][i]
  yaw=[4,8,-19,3,9,-11,-7,21,-11,8,1,0,1,-6,10,-8][i]
  for k,(x,y,z) in enumerate(m.v[Q:],Q):
   u,q=rot(x-.048,z-1.514,-down)
   x,y=rot(u,y,yaw)
   m.v[k]=(.048+x,y,1.514+q)
  if backpack:
   form(m,[(-.131,0,.914,.067,.099),(-.157,0,.943,.089,.133),(-.156,0,1.174,.105,.149),(-.133,0,1.318,.087,.137),(-.109,0,1.363,.053,.071)],pack,13,.012)
   m.orb(-.222,0,1.072,.056,.127,.115,pack)
   m.rod((-.254,-.105,1.136),(-.254,.105,1.136),.007,'Black',6)
   for s in (-1,1):
    m.line([(-.13,s*.077,1.314),(.012,s*.132,1.423),(.091,s*.149,1.382),(.133,s*.132,1.244),(.002,s*.188,1.063),(-.151,s*.12,.972)],.032,.021,'Cloth')
  if i in (4,14,15):
   m.pillar(.195,.193,1.112,.007,.932,'Nickel',7)
   m.pillar(.195,.193,2.041,.016,.089,'Black',7)
   for a in range(0,360,30):
    poles=[]
    for b in (a,a+15,a+30):
     p=[(.195,.193,2.058),(*pol(.294,b,.195,.193),2.017),(*pol(.501,b,.195,.193),1.942),(*pol(.589 if b%30==0 else .546,b,.195,.193),1.84)]
     if not b%30:m.line(p,.006,.006,'Nickel')
     poles.append(p)
    for p,q in zip(poles,poles[1:]):
     umbrella={4:'Cloth',14:'RainUmbrella',15:'Ink'}[i]
     m.face(umbrella,p[0],p[1],q[1])
     for e in [1,2]:m.face(umbrella,p[e],p[e+1],q[e+1],q[e])
  if i in (11,12):
   m.box(.33,0,1.146,.017,.082,.16,'Black')
def people():
 for i in range(16):person(i)
