"""Ceremonial T-junction. The plaza is drawn in the 45 degree local frame."""
from terrain import *
from shapely.geometry import box
rng=random.Random(53914)
frame0=(*axis(0,0),0,45)
def arc(x,r,R,a,b,n=11):
 return [(x+R*cos(radians(t)),-r+R*sin(radians(t)))for t in evenly(a,b,n)]
def build():
 t=frame0
 z=-.3031; top=-.1435
 with Mesh('润泽广场 · 弧石、路口与排水','gate',t,code='G-04') as m:
  def kerb(p,depth=.263):
   for i,(a,b) in enumerate(zip(p,p[1:])):
    n=math.ceil(hypot(a[0]-b[0],a[1]-b[1])/1.271)
    angle=degrees(atan2(b[1]-a[1],b[0]-a[0]))
    w=hypot(a[0]-b[0],a[1]-b[1])/n
    for j in range(n):
     u=(j+.5)/n;x=a[0]+(b[0]-a[0])*u;y=a[1]+(b[1]-a[1])*u
     mat='StoneBorder' if (45*i+j)%8 in [1,5] else 'Granite'
     m.box(x,y,top-.426,w-.006,depth,.426,mat,angle)
     m.box(x,y,top-.032,w-.005,depth+.017,.025,'Edge' if (3*i+j)%4 else 'StoneBorder',angle)
  def grate(x,y,a):
   m.box(x,y,z-.031,.822,.417,.035,'Steel',a)
   for i in range(8):
    for k in (-1,1):
     m.tile(*at(x,y,a,(i-3.5)*.087,.092*k),z+.006,.038,.132,'Black',a)
   m.tile(x,y,z+.005,.049,.37,'Zinc',a)
  def cover(x,r,sz=1):
   for i,(rad,s) in enumerate([(.423,'Steel'),(.392,'Zinc'),(.378,'Black'),(.356,'Steel'),(.339,'ServiceGrey'),(.323,'Zinc')]):
    m.pillar(x,-r,z-.021,rad*sz,.023+i*.00068,s,36)
   for j in range(-4,5):
    w=sqrt(.31**2-(j*.062)**2)
    for k in range(-int(w/.065)+1,int(w/.065)):
     if abs(k)<3 and abs(j)<2:continue
     m.tile(x+k*.065*sz,-r+j*.062*sz,z+.0063,.038*sz,.018*sz,'Steel',48 if (j+k)%2 else -48)
   m.tile(x,-r,z+.0064,.22*sz,.076*sz,'Steel')
  # Cross streets, storm grates and lightly worn paint.
  m.box(0,-286,z-.415,93.94,9.235,.415,'Road')
  m.box(0,-279.053,top-.481,83.17,4.74,.48,'Paver')
  kerb([(-41.53,-281.31),(41.53,-281.31)])
  for q in (-1,1):
   m.box(q*17.8,-296.41,z-.43,10.918,11.602,.430,'Road')
   for x,r in [(11.97,296.49),(12.01,301.31),(23.66,296.37),(24.05,300.32)]:grate(q*x,-r,90)
   for x in [8.17,23.22,36.64]:grate(q*x,-281.784,0)
   for x,r in [(10.91,284.57),(18.08,288.637),(26.56,282.43),(18.75,299.77)]:
    cover(x*q,r,.98 if q>0 else .91)
   # Nine crosswalk bars parallel to the edge of the square.
   for j in range(9):
    m.tile(q*32.23,-281.985-j*1.023,z+.0029,7.16,.465,'Marking')
   for x in [-1,1]:m.tile(q*32.23+x*3.566,-286.06,z+.0026,.146,8.612,'Marking')
   m.tile(q*38.08,-(288.18 if q<0 else 283.78),z+.0025,.192,4.18,'Marking')
   m.tile(q*42.35,-286,z+.0024,9.21,.163,'Marking')
   # Outer islands, finished to a rounded tangent. Round off the lane mouth in asphalt.
   out=arc(28.35,295.74,5.087,90,180,16)
   p=[(46,-290.651)]+out+[(23.26,-302.44),(46,-302.44)]
   m.prism([(q*x,y)for x,y in p],top-.411,.411,'Concrete','Paver')
   m.prism([(q*x,y)for x,y in [(23.18,-290.603),(28.37,-290.603)]+out[1:]],z-.411,.409,'Road')
   kerb([(q*x,y)for x,y in p[:-1]])
   lawn=arc(30.71,296.15,3.03,90,180)+[(27.68,-301.842),(44.,-301.842),(44.,-293.12)]
   lp=[(q*x,y)for x,y in lawn]
   m.prism(lp,top-.29,.387,'StoneBorder','Grass');kerb(lp+[lp[0]],.173)
   for j,(x,r) in enumerate([(29.9,296.28),(37.56,296.811),(44.17,297.31)]):
    instance('crown'+str((j+1)%3),q*x,-r,top+.042,(8.03,8.03,8.41),104*j+47,parent=t)
    m.pillar(q*x,-r,top+.05,.169,1.173,'TreePaint',14,.131)
    for k in range(7):
     instance('meadow',q*(x+rng.uniform(-1.74,1.67)),-r+rng.uniform(-1.971,1.68),top+.067,rng.uniform(.5,.87),parent=t)
   # Small tree islands on the edges of the square
   for j in range(3):
    x=q*(42.69+j*5.23); r=277.28-.36*j
    instance('tree_A' if j==1 else 'crown'+str(j),x,-r,-.308,9.13 if j==1 else 8.19,parent=t)
    m.pillar(x,-r,-.344,.162,1.311,'TreePaint',11,.136)
   for j in range(6):
    m.tile(q*(26.72+j*.91),-280.725,top+.0011,.762,.69,'Concrete')
  # Narrow forecourt between the flag pedestal and traffic.
  left=arc(-6.461,296.588,5.946,180,90,18);right=arc(6.461,296.588,5.946,90,0,18)
  med=[(-12.407,-302.35)]+left+right+[(12.407,-302.35)]
  m.prism(med,top-.433,.433,'Granite','Paver')
  kerb(med)
  for q,P in [(-1,left),(1,right)]:
   p=[(12.489*q,-290.603),(12.489*q,-296.588)]+(P if q<0 else P[::-1])
   m.prism(p,z-.499,.497,'Road')
   for r in (294.84,298.59):
    grate(q*(12.492 if r<296 else 12.89),-r,90-(13 if r<296 else 0)*q)
  # Narrow strip of earth and a white stone border at the flags.
  left=arc(-6.84,296.715,4.39,180,90,15)
  right=arc(6.84,296.715,4.39,90,0,15)
  p=[(-11.23,-301.48)]+left+right+[(11.23,-301.48)]
  m.prism(p,top-.061,.082,'Soil','Soil')
  kerb(p,.143)
  m.box(0,-298.97,top-.17,12.78,7.23,.468,'Granite')
  for j in range(-5,6):
   m.box(j*1.147,-295.38,.227,1.14,.456,.148,'Lime')
  for q in (-1,1):
   for j in range(6):
    m.box(q*6.21,-296.12-j*1.151,.227,.474,1.145,.148,'Lime')
 # Varying, flush surface patching. Placing each on the host lane avoids levitation.
 log('parvis')


def limestone(m,t):
 gr=random.Random(949)
 # The smooth limestone mesh and its dedicated unwrap are attached in
 # homecoming.finalize. Preserve the planting layout around the stone.
 for i in range(33):
  for _ in range(8+37*19*2):gr.random()
 for j in range(27):
  x,y=rot(6.24,0,j*360/27)
  a=gr.uniform(.48,1.22)
  instance('shrubB' if j%3 else 'shrubC',x,-232.74+y*.64,1.42,(1.47*a,1.14*a,1.43*a),parent=t)
 for x,y,r in [(-5.6,-3.4,1.2),(-4.21,-3.4,1.3),(-3.8,-3.4,1.14),(4.7,-3.71,1.15),(5.59,-3.6,1.06)]:
  instance('topiary',x,-232.74+y,1.34,(r*1.26,r*1.03,r*.649),parent=t)
 for i in range(14):
  x=gr.uniform(-5.68,5.54)
  instance('salvia',x,-236.77,1.373,(1.41,1.39,1.68),parent=t)
 for x in (-5.61,-2.71,3.14,5.79):
  lamp('置石 · 掠光',x,-236.42,1.673,73.,(1,.717,.48),.17,(0,1,.64),.68,t)

