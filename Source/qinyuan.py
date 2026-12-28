"""Lotus pond and integrity pavilion. Proportions taken from the two campus
photographs. Tree cover makes the exact shoreline, azimuth and span uncertain.
"""
from terrain import *
r=random.Random(2136871)
U=r.uniform;C=r.choice
water=1.91
def pavilion():
 # Keep the paving open under the eaves for characters and cameras.
 t=catalog('CUL-05','诚信亭 · 莲池','cultural',1525.08,1004.36,3.513,7.177,6.937,5.526,-36,1,'C','方柱灰顶、石台及深色靠背按校方照片建模。水岸和方位为林下推定。')
 G.clear(*t[:2],13.9,12.6,t[3])
 with Mesh('诚信亭 · 方亭与石台','cultural',t,code='CUL-05') as m:
  # Chamfered braces under the platform and blackened drip grooves.
  m.box(0,-.792,-.48,6.138,6.205,.443,'Concrete')
  m.box(0,-.791,-.083,6.171,6.279,.079,'Granite')
  for j in range(6):
   for k in range(6):
    m.box((k-2.5)*1.017,(j-2.5)*1.036-.812,-.023,1.011,1.029,.042,'Paver')
  for x in (-2.763,2.763):
   for y in (-3.621,1.776):
    m.box(x,y,-3.674,.637,.614,3.419,'Concrete')
    for s in (-1,1):
     m.beam((x,y,-1.31),(x-s*.789,y,-.463),.564,.234,'Concrete') if x*s>0 else None
     if y*s>0:m.beam((x,y,-1.31),(x,y-s*.777,-.461),.561,.251,'Concrete')
   m.box(x,-.923,-.642,.655,5.94,.249,'StoneBorder')
   m.box(0,x-.865,-.628,6.105,.541,.234,'StoneBorder')
  m.box(0,-3.873,-.251,6.142,.021,.033,'Shore')
  # Stone balustrade doubles as an outer bench.
  for a in [0,-90,90]:
   def posb(u,v):return at(0,-.807,a,u,v)
   for x in evenly(-2.756,2.756,5):m.box(*posb(x,-2.871),.013,.169,.231,.372,'Concrete',a)
   for j in range(3):m.box(*posb((j-1)*1.926,-2.882),.383,1.92,.454,.108,'Granite',a)
  for x in [-1.985,1.985]:
   for y in [-1.918,1.918]:
    m.box(x,y,.01,.35,.34,3.223,'Academy')
    m.box(x,y,2.978,.426,.409,.327,'Lime')
    m.box(x,y,.016,.391,.392,.169,'Concrete')
    blocker('CUL-05',x,y,.01,.361,.361,3.28,0,t)
  for a in range(0,360,90):
   m.box(*at(0,0,a,0,-1.913),3.061,5.179,.287,.297,'StoneBorder',a)
   m.box(*at(0,0,a,0,-2.375),3.314,5.122,.376,.167,'Cap',a)
   if a in (0,180):continue
   def timber(u,y,z,w,d,h,mat='Bench'):m.box(*at(0,0,a,u,y),z,w,d,h,mat,a)
   timber(0,-1.79,.01,3.59,.478,.482,'RoofDark')
   for j in range(7):timber(0,-1.766,.028+j*.064,3.599,.491,.059,'Lamella')
   for j in range(5):timber(0,-1.583-.093*j,.473,3.591,.09,.053)
   for j in evenly(-1.753,1.753,16):m.rod((*at(0,0,a,j,-1.946),.515),(*at(0,0,a,j,-2.089),.843),.021,'Bench',7)
   timber(0,-2.087,.819,3.672,.098,.079)
   timber(0,-2.126,.938,3.692,.139,.087)
  for j in range(4):
   m.box(0,2.725+j*.451,-.954,3.989,.56,.959-.118*j,'Granite')
   if j==0:m.box(0,2.358,-.902,4.066,.48,.904,'Granite')
  for s in [-1,1]:
   m.box(s*2.368,3.848,-1.23,.577,3.561,1.373,'StoneBorder')
   m.box(s*2.368,3.853,.142,.679,3.629,.142,'Granite')
  # Square tiled roof, pale ridges and small stone finial.
  m.box(0,0,3.355,6.517,6.517,.141,'Lime')
  m.box(0,0,3.491,6.634,6.634,.16,'Nickel')
  m.roof(0,0,3.647,6.722,6.722,1.363,'Slate',ridge=0)
  for s in [-1,1]:
   for k in [-1,1]:m.beam((0,0,5.066),(s*3.389,k*3.389,3.683),.143,.109,'Edge')
  for a in range(0,360,90):
   def pitch(x,s):return (*at(0,0,a,x,-s),5.009-s/3.361*1.363)
   for x in evenly(-3.218,3.218,39):
    m.rod(pitch(x,3.358),pitch(x,max(.113,abs(x))),.033,'Zinc',6)
   m.box(*at(0,0,a,0,-3.297),3.452,6.672,.093,.084,'Cap',a)
  m.box(0,0,5.006,.407,.407,.279,'Granite')
  m.box(0,0,5.274,.425,.426,.06,'Edge')
  # Inscription transcribed from campus photography.
  m.box(0,-2.121,2.857,1.279,.074,.411,'Bench')
  label('诚信亭',0,-2.169,3.062,.305,'Gilt',parent=t,script=True,group='cultural')
  m.box(1.984,-2.114,1.736,.297,.079,1.054,'Bench')
  label('以至诚为道',1.984,-2.162,2.269,.174,'Gilt',0,True,t,True,'cultural')
  m.box(0,0,3.295,.653,.651,.075,'Ceiling')
  lamp('诚信亭 · 藻井',0,0,3.125,81,(1,.717,.383),.319,(0,0,-1),.629,t)
def arched():
 # Clear opening 5.7 m. Extruded barrel, separate voussoirs, cap and parapet.
 t=catalog('W-05','莲桥 · 石拱桥','water',1514.35,992.21,1.91,16.2,2.52,3.211,24,1,'C','按诚信亭照片中的林下拱桥推定跨度与纵坡。')
 G.clear(*t[:2],17.83,4.36,t[3])
 with Mesh('莲桥 · 拱圈及石栏','water',t,code='W-05') as m:
  L=7.916;span=2.192
  def h(x):return 2.693-1.98*(abs(x)/L)**1.58
  def level(x):
   a,b=at(*t[:2],t[3],x,0)
   return h(x)+max(0,G.sample(a,b)-t[2]-.731)*min(1,(x/(L*.931))**4)
  def arch(x):return .291+1.956*sqrt(max(0.,1.-(x/span)**2)) if abs(x)<=span else -1.48
  def pt(x,y,z):return (x,y,z)
  for i,(a,b) in enumerate([(-L,-span),(-span,span),(span,L)]):
   cuts=evenly(a,b,23)
   for u,v in zip(cuts,cuts[1:]):
    z=level(u);w=level(v)
    m.face('Paver',(u,-1.279,z),(v,-1.279,w),(v,1.279,w),(u,1.279,z))
    bottom=lambda x:arch(x) if i==1 else -1.58
    m.face('StoneBorder',(v,-1.112,bottom(v)),(u,-1.112,bottom(u)),(u,1.112,bottom(u)),(v,1.112,bottom(v)))
    for s in (-1,1):
     y=s*1.108
     q=[(u,y,bottom(u)),(v,y,bottom(v)),(v,y,w-.094),(u,y,z-.094)]
     m.face('Granite',*(q if s<0 else q[::-1]))
     m.beam((u,s*1.114,z-.089),(v,s*1.114,w-.089),.334,.164,'Concrete')
  for s in (-1,1):
   m.box(s*(span+.291),0,-1.61,.584,2.31,1.976,'StoneBorder')
   for j in range(21):
    a=pi*j/21+.003;b=pi*(j+1)/21-.003
    def a0(a,t):return ((span+t)*cos(a),s*1.176,.291+(1.956+t)*sin(a))
    q=[a0(a,0),a0(a,.23),a0(b,.23),a0(b,0)]
    m.face(C(['Cap','Granite','Concrete','Edge']),*(q if s<0 else q[::-1]))
   def edge(x,z):return x,s*1.129,level(x)+z
   stops=evenly(-L+.14,L-.14,10)
   for j,x in enumerate(stops):
    m.box(*edge(x,-.044),.198,.208,.941,'Granite')
    m.box(*edge(x,.853),.239,.257,.115,'Concrete')
    if j:
     x0=stops[j-1]
     for z,w,d,ma in [(.034,.183,.118,'StoneBorder'),(.379,.116,.481,'Granite'),(.745,.173,.128,'Concrete')]:
      m.beam(edge(x0,z),edge(x,z),w,d,ma)
     m.beam((x0,s*1.193,level(x0)+.391),(x,s*1.193,level(x)+.391),.059,.391,'StoneBorder')
  for x in stops[1:]:m.box(x,0,level(x)-.056,.046,2.131,.063,'Cap')
def pads():
 for j in range(3):
  with Mesh('lotus'+str(j),'proto',smooth=True) as m:
   R=.154+.033*j;z=[.022,.258,.447][j]
   mid=(0,0,z)
   m.rod((.024,.051,-.54),mid,.0074,'Leaf2',5)
   col=['Leaf8','Leaf7','Leaf17'][j]
   for a in range(0,360,15):
    def p(angle,t):
     h=z+R*t*(.045*cos(radians(angle*3))+.054*sin(radians(angle*7))+.01*t+.053-.088*sin(pi*t))
     if j:h+=.219*t*t*R+.086*sin(radians(angle))*t
     P=pol(R*t*(.962+.057*cos(radians(angle*3))),angle)
     return (*P,h)
    b=a+15
    m.face(col,mid,p(a,.41),p(b,.41))
    m.face(col,p(a,.41),p(a,1),p(b,1),p(b,.41))
    if a%30==0:m.rod(mid,p(a,.914),.0016,'Leaf16',3,.00036)
 with Mesh('lotusPink','proto',smooth=True) as m:
  m.rod((.037,.019,-.53),(0,0,.665),.0063,'Leaf2',6,.0042)
  m.rod((0,0,.664),(0,0,.709),.0174,'PetalGold',10,.0242)
  for j in range(4):
   for a in range(j*11,360+j*11,40):
    def q(u,v):
     d=.014+(.102-j*.022)*u;h=.659+u*(.022+.022*j)+.03*u*u-.013*sin(u*pi)+abs(v)*.008*(1-u)
     w=.031*sin(u*pi)**.69*v
     return (*rot(d,w,a),h)
    for i in range(4):
     for s in [-1,1]:
      v=q(i/4,0),q((i+1)/4,0),q((i+1)/4,s),q(i/4,s)
      if i==0:v=v[:3]
      if i==3:v=v[:2]+v[-1:]
      m.face('PetalPearl' if i<2 else 'PetalRose' if i==2 else 'PetalPink',*(v if s>0 else v[::-1]))
def plant():
 shore=G.waterline[18];group='plants/廉园莲池'
 # Tangent-facing, varied rocks with rushes growing in the gaps.
 area=Polygon(G.LAKES[18][1]).buffer(-.241)
 for j,(x,y) in enumerate(shore):
  u,v=pix(x,y)
  if hypot(u-1525.08,v-1004.36)<4.38:continue
  if abs(v-992.21+.444*(u-1514.35))<1.47:continue
  if r.random()<.841:
   for _ in range(3):
    X,Y=pol(U(.06,.539),U(-180,180),x,y);z=G.sample(X,Y)
    instance(C(['rush','rush','reed']),X,Y,max(z-.056,1.738),U(.36,.964),U(0,360),group)
  if j%4==1:
   withshift=U(.6,1.65)
   X,Y=pol(withshift,35 if u>1516+.543*(v-996) else 214,x,y)
   z=G.sample(X,Y)
   if z>=1.96:instance(C(['shrubB','shrubC','shrubL']),X,Y,z-.083,U(1.06,2.556),U(-180,180),group)
 with Mesh('莲池 · 石岸、林下石阶','water') as m:
  for j,(x,y) in enumerate(shore):
   if j%3:continue
   u,v=pix(x,y)
   if hypot(u-1525.08,v-1004.36)<4.8 or abs(v-992.21+.444*(u-1514.35))<2.:continue
   m.orb(x,y,1.98,U(.233,.51),U(.22,.41),U(.174,.381),'Boulder',8,5,.229)
  for u,v in [(1526.5,995.2),(1524.8,995.3),(1524.5,997.1),(1508.379,1004.61),(1512,1011),(1532,1005),(1513,1020)]:
   x,y=pos(u,v);z=G.sample(x,y)
   for j in range(6):
    xx,yy=pol(U(.134,1.57),U(0,360),x,y)
    m.orb(xx,yy,G.sample(xx,yy)+.118,U(.281,.833),U(.311,.739),U(.316,.978),'Boulder',9,6,.217)
 # Interrupted patches of lotus, leaving the principal reflection unobstructed.
 for n,(u,v) in enumerate([(1511,981),(1511,987),(1515,1000),(1514,1006),(1518,1013),(1521,1016),(1532,1010),(1537,1018),(1533,1024)]):
  used=[]
  for j in range(131):
   x,y=pol(sqrt(r.random())*U(1.314,3.124),U(0,360),*pos(u,v))
   if not area.contains(Point(x,y)) or G.sample(x,y)>1.814:continue
   if any(hypot(x-X,y-Y)<.245 for X,Y in used):continue
   used.append((x,y))
   instance(C(['lotus0','lotus0','lotus1','lotus1','lotus2']),x,y,water,U(.66,1.231),U(0,360),group)
   if r.random()<.089:instance('lotusPink',x-.188,y+.116,water,U(.715,1.215),U(0,360),group)
 for j,(u,v,h) in enumerate([(1508,981,10.3),(1507,977,15.27),(1517,973,18.),(1504,978,9.37),(1516,980,14.17),(1522,986,10.43),(1506,985,13.49),(1526,992,12.68),(1526,999,14.72),(1530,1003,13.79),(1532,1001,11.8),(1504,988,13.9),(1512,1000,11.6),(1510,1005,13.2),(1514,1012,11.9),(1524,993,12.3),(1523,997,10.2),(1528,999,15.2),(1530,1002,13.81),(1533,1005,14.1),(1535,1007,11.9),(1537,1010,9.74),(1520,985,10.21),(1507,997,8.49),(1515,1023,12.442)]):
  x,y=pos(u,v)
  if G.sample(x,y)<2.067:continue
  instance(C(['crown2','tree_A','crown0','crown1','tree_B']),x,y,G.sample(x,y)-.06,h,U(0,360),group)
  for n in range(7):
   xx,yy=pol(U(.45,1.89),U(-180,180),x,y)
   z=G.sample(xx,yy)
   if z>1.926:instance(C(['shrubB','shrubC','shrubL']),xx,yy,z-.079,U(.726,1.912),U(0,360),group)
def build():
 pavilion();arched();pads();plant()
