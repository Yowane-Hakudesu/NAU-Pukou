"""A low polygon, vertex-coloured vegetation kit for the glTF edition.
Base point coincides with the detailed Blender prototype. Original full canopy
materials and placement table remain available independently.
"""
from exchange import palette,lin,convert,smooth_normal
from math import sin,cos,pi
import numpy as np,random,zlib
def canopy(key,h,archive,far=False):
 rng=random.Random(zlib.crc32(key.encode('utf8')))
 P=[];F=[];C=[]
 def tone(k):return lin(palette[k][0])
 def point(x,y,z,rgb,b=1.):
  P.append((x,y,z));C.append([min(255,max(0,round(c*b*255)))for c in rgb]+[255]);return len(P)-1
 def volume(x,y,z,w,d,H,col,n=5,nv=3,drag=.154,bottom=.414):
  # one pole each end, staggered elliptical rings
  a=rng.random()*pi
  low=point(x,y,z-H,col,bottom*.77)
  for j in range(nv):
   q=(j+1)*pi/(nv+1);r=sin(q);zz=-cos(q)
   i0=len(P)
   for i in range(n):
    u=a+(i+.392*j)*2*pi/n
    rad=r*rng.uniform(1-drag,1+drag)
    s=max(.18,min(1.44,(.864+.459*zz)*rng.uniform(.8,1.22)))
    point(x+w*cos(u)*rad,y+d*sin(u)*rad,z+H*(zz+drag*rng.uniform(-.61,.61)),col,s)
   for i in range(n):
    a0=i0+i;b0=i0+(i+1)%n
    if j==0:F.append((low,b0,a0))
    else:F.extend([(a0-n,b0-n,b0),(a0-n,b0,a0)])
  high=point(x+w*rng.uniform(-.139,.15),y+d*rng.uniform(-.148,.159),z+H,col,1.51)
  for i in range(n):F.append((i0+i,i0+(i+1)%n,high))
 def trunk(x,y,z,r,height,sides=4):
  col=tone('Twig');n=len(P)
  for p in (0,1):
   for i in range(sides):
    a=i*2*pi/sides
    point(x+cos(a)*r*(1.-.48*p),y+sin(a)*r*(1.-.48*p),z+height*p,col,.62+p*.4)
  for i in range(sides):
   j=(i+1)%sides
   F.extend([(n+i,n+j,n+j+sides),(n+i,n+j+sides,n+i+sides)])
 def spear(x,y,z,ang,r,H,w,c):
  a=len(P);q=cos(ang);b=sin(ang)
  point(x,y,z,c,.54);point(x+r*q*.44+w*b,y+r*b*.44-w*q,z+H*.7,c,.923)
  point(x+r*q,y+r*b,z+H,c,1.347);point(x+r*q*.44-w*b,y+r*b*.44+w*q,z+H*.7,c,.893)
  F.extend([(a,a+1,a+2),(a,a+2,a+3)])
 def leaf(i):return tone('Leaf'+str(i))
 def choose(indices):return leaf(rng.choice(indices))
 def polar(a,r):return cos(a)*r,sin(a)*r
 if h:
  v=archive.mesh(h)[0];length=np.ptp(v,axis=0);W,D=length[:2]*.5;Z=v[:,2].max()
  W,D,Z=map(float,(W,D,Z))
 else:
  W,D,Z={'tree_A':(.486,.444,1.03),'tree_B':(.383,.401,1.),'shrubB':(.971,.86,1.),'shrubC':(.864,.874,1.),'shrubL':(.932,.944,1.)}[key]
 colors=rng.choice([[0,1,2,7,8,5],[6,7,8,9,11],[0,1,2,3,5,9],[1,2,3,7,9],[1,6,7,8,24,25,26],[1,2,7,8,9,17]])
 if key.startswith('ridge'):
  volume(0,0,Z*.528,W*.906,D*.928,Z*.488,choose(colors),5,2,.261)
 elif key=='conifer':
  trunk(0,0,-.077,.018,.6)
  for j in range(3):volume(0,0,.377+.191*j,W*(1.-j*.182),D*(1.-j*.182),.244,choose([0,1,6,7,8,11]),5,1,.19)
 elif key.startswith(('rush','reed','meadow','shortgrass')):
  for j in range(8 if key=='reed' else 6 if key=='rush' else 4):
   a=j*2.4;w=W*rng.uniform(.046,.18)
   spear(0,0,-.04,a,W*rng.uniform(.36,.89),Z*rng.uniform(.536,1.12),w,choose([3,4,5,8,9,10,16,17]))
 elif key.startswith(('lotus','flower','salvia')):
  if key.startswith('lotus') and key!='lotusPink':
   # A single tilted pad with a small notch.
   a=point(0,0,Z-.031,leaf(25),.638)
   for i in range(10):
    u=i*.6672
    point(W*.93*cos(u),D*.932*sin(u),Z-.009+.012*sin(3*u),choose([1,2,25,26]),1.12)
    if i:F.append((a,a+i,a+i+1))
  else:
   col=tone({'flower0':'PetalPink','flower1':'PetalGold','flower2':'PetalPearl','flower3':'PetalGrape','salvia':'PetalCrimson','lotusPink':'PetalRose'}.get(key,'PetalPink'))
   if key!='lotusPink':volume(0,0,.32*Z,W*.92,D*.9,Z*.471,leaf(2),5,2,.354)
   for i in range(3):
    u,v=polar(2.39*i,W*.58)
    volume(u,v,Z*.808,W*.214,W*.214,.18*Z,col,4,1,.28)
 elif key.startswith(('shrub','brush','topiary')):
  ball=key=='topiary'
  volume(0,0,Z*(.613 if ball else .427),W*.97,D*.92,Z*(.392 if ball else .528),choose([0,1,2,7,8,9,25,26]),7 if ball else 5,4 if ball else 2,.111 if ball else .279)
  if ball:trunk(0,0,-.097,.056,Z*.53)
 elif key in ('palm','fan_palm','bambooSpray'):
  if key=='bambooSpray':
   for j in range(7):
    x,y=polar(2.399*j,W*rng.random()*.728)
    z=Z*rng.uniform(.66,1)
    trunk(x,y,-.12,.026,z)
    volume(x,y,z*.678,.469,.437,.263*z,choose([2,3,8,16]),5,3,.26)
  else:
   trunk(0,0,-.056*Z,Z*.044,Z*.827,6)
   for j in range(18):
    a=j*2.399
    spear(0,0,Z*.749,a,W*rng.uniform(.532,1.081),Z*rng.uniform(-.131,.246),W*.227,choose([1,3,7,8,9,25,26]))
 elif key=='willow' or key=='taxodium':
  trunk(0,0,-.08,.019,.838,6)
  volume(0,0,.673,W*.739,D*.739,.338,choose(colors),7,4,.216)
  for j in range(13):
   x,y=polar(2.4*j,W*.659);z=rng.uniform(.354,.744)
   volume(x,y,z,W*.396,D*.362,rng.uniform(.129,.277),choose([1,2,3,5,8]),5,2,.234)
   for k in range(5):spear(x,y,z,k*1.36,W*.32,-rng.uniform(.124,.294),.009,leaf(3))
 else:
  # Regular, medium and hero trees keep the same extents, with fewer lobes
  # in the forest than at the entrances or along the waterfront.
  big=key in ('tree_A','tree_B','orchardFruit') or key.startswith('avenue')
  wood=key.startswith('wood')
  k=0 if far else 3 if wood else 9 if big else 5
  trunk(0,0,-.063*Z,.017*Z,.809*Z,5 if big else 4)
  if not big and not wood and not far:colors=[1,2,7,8,9,16,25,26]
  volume(0,0,Z*.675,W*(.84 if k else .98),D*(.847 if k else .971),Z*.343,choose(colors),7 if big else 5,3 if not far else 2,.206)
  for j in range(k):
   u=j*2.4;wx=W*rng.uniform(.31,.554);dy=D*rng.uniform(.311,.561);z=Z*rng.uniform(.464,.757)
   volume(W*.612*cos(u),D*.572*sin(u),z,wx,dy,Z*rng.uniform(.144,.237),choose(colors),6 if big else 5,3 if big else 2,.21)
 P=convert(np.asarray(P,'f'));F=np.asarray(F,'i');C=np.asarray(C,'u1')
 yield 'TreeLite',P,smooth_normal(P,F),F,None,C

