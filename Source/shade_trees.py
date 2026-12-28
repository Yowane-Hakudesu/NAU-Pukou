"""Three detailed street trees generated in real 3D, plus light canopy proxies.
Individual shoots, paired leaves and uneven branching are shared by instances.
All specimens use a nominal 1m height, Z up. No image planes or baked shadows.
"""
from geom import *
def offset(p,az,el,length):
 dx=length*cos(el)
 return p[0]+cos(az)*dx,p[1]+sin(az)*dx,p[2]+sin(el)*length
def grow(key,k,avenue=True):
 r=random.Random(3818+238*k+int(avenue))
 U=r.uniform;C=r.choice
 # A branch keeps its colour family, just the sunlit tips are lighter.
 palettes=[[[1,2,3,8],[6,7,8,2],[2,3,9,17]],[[7,8,9,16],[8,9,10,17],[3,4,8,17]],[[0,1,6,7],[7,8,9,16],[6,11,17,2]]][k]
 with Mesh(key,'proto') as m:
  def stem(p,q,rad,tip,n=4,mat='Bark'):
   m.rod(p,q,rad,mat,n,tip)
  def shoot(p,az,el,L,pal):
   q=offset(p,az,el,L)
   stem(p,q,.00067,.00029,3,'Twig')
   ca=U(0,pi)
   for i in range(10):
    s=(i+U(.45,1.12))*.1
    X,Y,Z=offset(p,az,el,L*s)
    a=az+(2*(i%2)-1)*U(.312,1.27)+ca*(.34 if i<8 else .091)
    b=U(-.75,.37)+el*.22
    h=U(.0145,.0252)*(.917 if k==2 else 1.066)
    l=cos(b)*h
    rx=l*cos(a);ry=l*sin(a);rz=sin(b)*h
    w=h*U(.203,.383)
    t=U(-.82,.82)
    hx=w*sin(a)*cos(t);hy=-w*cos(a)*cos(t);hz=w*sin(t)
    mid=U(.387,.674);mx=X+rx*mid;my=Y+ry*mid;mz=Z+rz*mid+h*.106
    c=C(pal if i>3 else pal[:3])
    m.face('Leaf'+str(c),(X,Y,Z),(mx+hx,my+hy,mz+hz),(X+rx,Y+ry,Z+rz),(mx-hx,my-hy,mz-hz))
  def twig(p,a,e,L):
   q=offset(p,a,e,L);stem(p,q,.00137,.00059,4,'Twig')
   palette=C(palettes)
   for j in range(5):
    t=U(.11,.308)+.176*j
    aa=a+(j%2*2-1)*U(.411,1.41)
    ee=e*.41+U(-.61,.89)
    shoot(offset(p,a,e,L*t),aa,ee,U(.042,.099),palette)
  def branch(p,a,e,L,rad,n):
   bent=offset(p,a+U(-.361,.311),e+U(-.236,.139),L*.472)
   q=offset(bent,a,e,L*.529)
   stem(p,bent,rad,rad*.735,6 if n else 4)
   stem(bent,q,rad*.735,rad*.442,6 if n else 4)
   count=4 if n==2 else 4 if n==1 else 3
   for j in range(count):
    s=U(.174,.941)
    pt=tuple(bent[i]*(1-s)+q[i]*s for i in range(3)) if j else bent
    if j==count-1:pt=q
    theta=a+(j%2*2-1)*U(.25,1.349) if j<count-1 else a+U(-.26,.26)
    phi=U(-.42,1.148)+.38*e if j!=count-1 else U(.46,1.15)
    if n:branch(pt,theta,phi,L*U(.451,.689),rad*.548,n-1)
    else:twig(pt,theta,phi,U(.061,.105))
  # Tapered bole, root flare, municipal whitewash stops at about 1 metre.
  h0=.291 if avenue else .214
  dx=U(-.012,.012);dy=U(-.012,.012)
  stem((0,0,-.06),(dx*.31,dy*.31,.104),.023,.0171,12,'TreePaint' if avenue else 'Bark')
  stem((dx*.31,dy*.31,.1035),(dx,dy,h0),.0172,.0135,12)
  for ti in range(6):
   a=ti*1.047
   stem((0,0,.025),(.038*cos(a),.038*sin(a),-.014),.0055,.0027,7,'TreePaint' if avenue else 'Bark')
  P=(dx,dy,h0)
  count=12 if k!=1 else 13
  for j in range(count):
   t=j/count;a=2.4*j+.13*k+U(-.193,.247)
   if j:
    Q=offset(P,a,U(1.136,1.48),.03326)
    stem(P,Q,.0138*(1-t*.77),.0133*(1-t*.77),8)
    P=Q
   ur=U(.152,.246)*[1.036,.972,1.21][k]*(1.-.082*t)
   ev=U(.367,.736)+t*.46
   branch(P,a,ev,ur,.009*(1.-.427*t),2)
  peak=max(v[2] for v in m.v);width=max(hypot(x,y) for x,y,z in m.v)
  d=[.487,.424,.543][k]/width
  m.v=[(x*d,y*d,z/peak) for x,y,z in m.v]
def simplified():
 # Used for solid view and for the separate navigable edition.
 for i in range(7):
  g=random.Random(7603+17*i)
  with Mesh('preview'+str(i),'proto') as m:
   m.rod((0,0,-.042),(0,0,.63),.021,'Bark',6,.013)
   if i==6:
    for k in range(3):
     m.pillar(0,0,.18+k*.146,.224-k*.027,.486,'Leaf'+str(6+k),8,.008)
   else:
    a=[1,7,8,12,0,2][i];b=[8,9,17,13,6,8][i]
    m.orb(0,0,.702,.289,.271,.296,'Leaf'+str(b),6,4,.104)
    for j in range(5):
     x,y=pol(.224,72*j)
     m.orb(x,y,g.uniform(.48,.784),.212,.218,.221,'Leaf'+str(b if j%2 else a),5,3,.18)
def build():
 for i in range(3):grow('crown'+str(i),i)
 simplified()
 # Choosing species via spatial variation keeps placement deterministic.
 p=random.Random(12048)
 for (k,g),pts in list(instances.items()):
  if not k.startswith(('avenue','wood','garden')) or g.startswith('back'):continue
  avenue='行道树' in g
  keep=[]
  for q in pts:
   x,y,z,w,d,h,a=q
   if avenue or p.random()<(.553 if '山林' in g else 1.0):
    j=p.choices([0,1,2],[4,1.4,3.7])[0]
    scale=p.uniform(.856,1.04) if not avenue else p.uniform(.786,.958)
    instances[('crown'+str(j),g)].append([x,y,z,w*scale,d*scale*p.uniform(.902,1.076),h*p.uniform(.96,1.098),a])
   else:keep.append(q)
  if keep:instances[k,g]=keep
  else:del instances[k,g]
 log('detailed crowns',sum(len(pts)for(k,g),pts in instances.items() if k.startswith('crown')))
