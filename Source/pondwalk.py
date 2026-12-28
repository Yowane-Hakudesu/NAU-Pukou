"""From two neighbouring September frames. This is a possible sightline
through the pond at the NE side of the gate axis, not a geotagged location.
"""
from terrain import *
from grove import lance,tuft,leaf
from eastgarden import trunk
rr=random.Random(72059)
U=rr.uniform
C=rr.choice
def leafling(m,p,angle,length,shape):
 # A central rib and two folded halves give a sharp silhouette in backlight.
 a=radians(angle)
 ax,ay=cos(a),sin(a);bx,by=-ay,ax
 H=length*U(.28,.66)
 width=length*U(.178,.24)
 twist=U(-.44,.45)
 def pt(t,w):
  l=t*length
  return (p[0]+ax*l+w*bx*width,p[1]+ay*l+w*by*width,p[2]+length*.15*sin(t*pi)-t*t*H+width*(w*twist-abs(w)*.18))
 color=leaf(shape)
 for s in [-1.,1.]:
  A=pt(.271,s*.689);B=pt(.574,s)
  m.face(color,p,A,pt(.261,0.))
  m.face(color,pt(.261,0.),A,B,pt(.567,0.))
  m.face(color,B,pt(.83,s*.657),pt(.833,0.),pt(.567,0.))
  m.face(color,pt(.83,s*.657),pt(1.,0.),pt(.833,0.))
def orchard_tree():
 # Units in this prototype are metres, not normalised tree height.
 with Mesh('orchardFruit','proto',smooth=True)as m:
  trunk(m,[(0,0,-.219),(.027,.006,.044),(.044,.033,.811),(.067,.061,1.001),(.084,.127,1.263),(.046,.246,1.774),(-.16,.32,2.618)], [.152,.13,.099,.084,.079,.056,.038],True,18)
  for q in [32,131,214,283]:
   trunk(m,[(0,0,.261),(*pol(.115,q),.068),(*pol(.273,q),-.061),(*pol(.467,q),-.142)],[.077,.045,.032,.017],True,8)
  def limb(p,az,l,b,r,e):
   def q(s):return (*pol(s*l,az+U(-6,6),*p[:2]),p[2]+s*b+U(-.058,.058)*l)
   M=q(.462);Q=q(1.)
   trunk(m,[p,q(.266),M,q(.739),Q],[r,r*.806,r*.689,r*.5,r*.339],False,8 if e else 5)
   if e>0:
    limb(Q,az+U(-31,37),l*U(.48,.75),b*U(.29,.78),r*.486,e-1)
    for s in (-1,1):limb(M,az+s*U(36,91),l*U(.47,.91),b*U(.19,.71),r*.479,e-1)
   else:
    base=C([0,1,2,3,4,5,6,7,20,22,26,27,29])
    for _ in range(3):
     d=az+U(-82,81);start=Q if rr.random()<.6 else M
     p1=(*pol(U(.091,.266),d,*start[:2]),start[2]+U(.017,.163))
     m.rod(start,p1,.0034,'Twig',4,.0014)
     for k in range(4):
      p2=tuple(blend*rr1+(1.-blend)*rr2 for rr1,rr2,blend in zip(p1,start,[.483+k*.167]*3))
      leafling(m,p2,d+U(-18,18)+k*103,U(.136,.234),base if rr.random()<.53 else C([1,2,4,7,8,20,26]))
  for i in range(10):
   p=(.07,.108,1.22+.083*i) if i<4 else (.018,.247,1.756)
   limb(p,i*137.52+35,U(.633,1.032),U(.656,1.34),U(.039,.062),2)
  for i in range(5):limb((-.154,.317,2.599),i*72.,U(.361,.728),U(.692,1.19),.0376,2)
  for i in range(46):
   x,y=pol(U(.17,1.102),137.54*i)
   tuft(m,x,y,U(2.732,3.773),U(.421,.741),[0,2,3,4,6,7,8,10,26,27],156,True,7,.823)

def bank():
 # The south-facing grassy alcove appears open in both photographs.
 for (key,grp),ls in list(instances.items()):
  if grp not in ['plants/山林','plants/林缘灌木','plants/行道树','plants/林下地被','plants/林缘草甸']:continue
  def keep(p):
   x,y,z,sx,sy,sz,az=p
   # On the far side, retain a lower canopy through the eave sightline,
   # as seen above the September trees. Back row and side crowns stay tall.
   if 174.<x<290. and -176.<y<-61. and sz>5.99:
    dx,dy=x-322.566,y+211.221
    along=-.5769*dx+.81682*dy
    lateral=abs(.81682*dx+.5769*dy)
    edge=.10987*along+2.
    if 62.<along<197. and lateral<edge+sz*.5:
     scaled=max(4.31,1.7+along*.0571-z)
     q=1-min(1.,max(0.,(lateral-edge+.06*sz)/max(1.,.48*sz)))
     if sz>scaled:
      factor=1.-q*(1.-scaled/sz)
      p[3]*=factor**.651;p[4]*=factor**.651;p[5]*=factor
   if not (276<x<355 and -246<y<-119):return True
   if sz<1.51:return True
   if 295<x<336.2 and -228.9<y<-132.31:return False
   if 282<x<301 and -181.6<y<-125.31 and sz>9.61 and grp=='plants/山林':return False
   return True
  ls[:]=[p for p in ls if keep(p)]
 # Edge of the orchard has an open whitewashed fork at the bottom.
 orchard_tree()
 group='plants/门前池畔'
 def place(name,x,y,h,a=None,dh=-.035):
  instance(name,x,y,G.sample(x,y)+dh,h,U(0,360)if a is None else a,group)
 for x,y,sz,az in [(322.371,-206.948,1.213,134.2),(328.793,-179.414,1.417,-51.),(326.634,-141.781,1.352,65.1),(313.816,-216.572,1.61,33.),(325.94,-215.294,1.074,29.)]:
  place('orchardFruit',x,y,sz,az,.0)
 for j in range(8):
  x,y=331.83,-212.6+5.917*j
  place('tree_B' if j%2 else 'tree_A',x,y,U(5.16,8.71))
 for x,y,h in [(309.6,-221.372,8.94),(321.383,-197.131,7.31),(321.9,-166.971,7.81),(291.7,-125.35,7.42),(310.8,-146.13,6.16)]:
  z=G.sample(x,y)
  if z>-.782:place('willow',x,y,h)
 for x,y,h in [(320.71,-210.24,1.59),(318.52,-210.54,1.87),(319.51,-207.36,1.17),(326.63,-209.17,1.76),(325.41,-210.63,2.214),(327.73,-181.36,1.61),(324.81,-190.9,1.85),(327.75,-152.63,2.052),(319.48,-143.52,2.482),(313.99,-156.49,2.917)]:
  place(C(['shrubB','shrubC','shrubL']),x,y,h)
 # Dense blade grass with short peppered leaves. A shallow slot channel steps
 # down towards the lake as in the foreground of the horizontal reference.
 samples=[]
 for a,b,x0,x1 in [(-219.,-178.,314.15,333.62),(-158.,-137.,305.,329.)]:
  for j in range(855):
   x=U(x0,x1);y=U(a,b);z=G.sample(x,y)
   if z<-.881 or G.roadmask[round(y)+1200,round(x)+1200]:continue
   if z<-.472:
    place('rush',x,y,U(.571,.877))
   else:
    name=C(['meadow','shortgrass','shortgrass'])
    if name=='meadow' and min(hypot(x-u,y-v)for u,v in [(322.56,-211.22),(328.64,-190.1),(326.21,-145.23)])<4.28:name='shortgrass'
    place(name,x,y,U(.69,1.388))
    if j%3==1:place('litter'+str(rr.randrange(4)),x,y,U(1.,2.43),U(0,360),.012)
 for x,y in G.waterline[10][::3]:
  if x<281.1:continue
  for k in range(3):
   X=x+U(-.591,.601);Y=y+U(-.623,.581)
   if -.971<G.sample(X,Y)<-.393:place('rush',X,Y,U(.77,1.38))
 with Mesh('门前池塘 · 浅草沟','site/湖畔细部') as m:
  curve=np.linspace([316.734,-209.74],[332.326,-200.33],21)
  for u,v in zip(curve,curve[1:]):
   a=degrees(atan2(v[1]-u[1],v[0]-u[0]))
   for s in [-1,0,1]:
    i,j=at(*u,a,0,s*.144);x,y=at(*v,a,-.007,s*.144)
    m.beam((i,j,G.sample(i,j)+.012),(x,y,G.sample(x,y)+.012),.071 if s else .233,.257 if s else .151,'StoneBorder' if s else 'Soil')
 # Sparse ornamental stems below the flag sightline.
 for x,y in [(311.714,-147.461),(313.58,-152.49),(316.487,-153.74),(318.634,-149.839),(323.01,-154.34)]:
  place(C(['crown0','crown1','tree_B']),x,y,U(3.661,4.743))
 for j,(x,y) in enumerate([(319.824,-205.72),(318.874,-201.712),(314.225,-199.107),(309.437,-198.326)]):
  for i in range(4):place('rush' if j%2 else 'meadow',x+U(-.64,.64),y+U(-.661,.661),U(.844,1.31))
 # Shadow of the overhanging cherry and the whitewashed foot of the other tree.
 place('orchardFruit',326.84,-147.99,1.923,161.94)
 place('shrubB',319.01,-212.372,1.481,-23.91)

