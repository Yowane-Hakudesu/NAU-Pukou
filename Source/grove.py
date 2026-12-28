"""Shared botanical prototypes and deterministic scatter. One point per instance.
Use common canopy meshes on ridges. Save the two high-detail CC0 tree species for
the shores, axial garden and entrance court. Mesh units for trees are 1 m height.
"""
from terrain import *
rng=random.Random(52021)
U=rng.uniform;C=rng.choice
def leaf(c):return 'Leaf'+str(c)
def lance(m,p,q,w,shade,bow=.14,yaw=None):
 x,y,z=p;X,Y,Z=q
 a=atan2(Y-y,X-x) if yaw is None else yaw
 r=w*.5
 mid=((x+X)*.5,(y+Y)*.5,(z+Z)*.5+bow*w)
 dl=U(-.3,.3)*w
 m.face(shade,p,(mid[0]+sin(a)*r,mid[1]-cos(a)*r,mid[2]-dl),q,(mid[0]-sin(a)*r,mid[1]+cos(a)*r,mid[2]+dl))
def tuft(m,x,y,z,r,colors,leaves=90,base=True,n=8,d=.65,shadow=None):
 # Irregular leaf area density over a loose ellipsoid, with small, ruffled shade cores.
 if base:m.orb(x,y,z,r*.75,r*.68,r*d*.62,leaf(colors[0] if shadow is None else shadow),n,max(4,n//2),.23)
 for i in range(leaves):
  a=U(-pi,pi);t=U(-1,1);h=sqrt(1-t*t);s=U(.57,1.04)
  dx=cos(a)*h*r;dy=sin(a)*h*r;dz=t*r*d
  W=r*U(.13,.327)
  ap=a+U(-.72,.72)
  P=(x+dx*s*.78,y+dy*s*.79,z+dz*s*.73)
  Q=(x+dx*s+W*.59*cos(ap),y+dy*s+W*.59*sin(ap),z+dz*s+U(-.74,.38)*W)
  lance(m,P,Q,W,leaf(C(colors)),.17)
def tree(key,colors,thin=1.,levels=2,isroad=False):
 crowns=[]
 with Mesh(key,'proto') as m:
  def branch(p,r,l,a,e,dep):
   x,y,z=p;dx=l*cos(a)*cos(e);dy=l*sin(a)*cos(e);dz=l*sin(e);bend=U(-.19,.19)*l
   q=x+dx,y+dy,z+dz
   mid=x+dx*.52-cos(a+.81)*bend,y+dy*.52+sin(a+.81)*bend,z+dz*.51
   m.rod(p,mid,r,'Bark',7,r*.89)
   m.rod(mid,q,r*.91,'Bark',6,r*.68)
   if dep:
    for j in range(3):
     ax=a+(j-1)*U(.74,1.38);el=U(.16,1.36) if j!=1 else U(.91,1.39)
     branch(q,r*.46,l*U(.44,.69),ax,el,dep-1)
   else:crowns.append(q)
  x=U(-.022,.022);y=U(-.018,.018)
  base=.302 if isroad else U(.18,.31)
  m.rod((0,0,-.056),(x,y,base),.024,'Bark',10,.015,True)
  if isroad:
   m.rod((0,0,-.01),(x*.34,y*.34,base*.34),.026,'TreePaint',10,.0237)
  for j in range(7):
   a=j*2.4+U(-.45,.45)
   z=base+.042*j
   if j:m.rod((x,y,z-.05),(x,y,z+.005),.013-.001*j,'Bark',7,.011-.001*j)
   elev=U(.36,.92)+j*.078
   length=U(.211,.302)*thin
   branch((x,y,z),.0095-j*.00054,length,a,elev,levels-1)
  L=max(p[2] for p in crowns)
  for j,(x,y,z) in enumerate(crowns):
   R=U(.129,.171) if levels<3 else U(.073,.119)
   R*=thin
   z=.64*z+.36*(.79*z/L+.095)
   tuft(m,x,y,z,R,colors,72 if levels==2 else (154 if levels==3 else 41),True,7,.81)
  # Let the tallest shoots occasionally break the skyline.
  for i in range(3):
   x,y,z=C(crowns)
   tuft(m,x*.46,y*.46,.81,U(.091,.135),colors,52,True,7,.87)
def conifer(key):
 with Mesh(key,'proto') as m:
  m.pillar(0,0,-.076,.022,1.02,'Bark',7,.0027)
  for i in range(21):
   z=.152+i*.039;k=(1-z);l=.266*k**.74
   a=i*132.52
   for j in range(5):
    aa=a+72*j
    x,y=pol(l*U(.75,1.16),aa);v=U(-.032,.058)
    m.rod((0,0,z),(x,y,z+v),.0051,'Twig',4,.0017)
    for u in range(7):
     r=(u+1)/7
     off=.46*l*(1.27-r)
     p=(x*r,y*r,z+v*r)
     for t in (-1,1):
      q=(*at(*p[:2],aa,off*.93,t*off),p[2]-.029+U(-.021,.027))
      lance(m,p,q,.34*l,leaf(C([0,6,24,25,25,26,27])),.25)
def topiary():
 with Mesh('topiary','proto') as m:
  m.pillar(0,0,-.1,.107,1.39,'Bark',9,.061)
  m.orb(0,0,1.13,.837,.843,.794,leaf(0),26,13,.057)
  for j in range(550):
   t=U(-.88,1.);s=sqrt(1-t*t)
   a=U(0,2*pi)
   c=C([[0,6,1,2,7],[24,25,26,7,11],[0,1,2,6,7]])
   tuft(m,.896*cos(a)*s,.896*sin(a)*s,1.14+.852*t,U(.103,.177),c,37,True,6,.92,0)
def willow():
 with Mesh('willow','proto') as m:
  m.rod((0,0,-.08),(-.04,.02,.31),.029,'Bark',11,.018)
  for i in range(12):
   a=i*137.5
   x,y=pol(U(.017,.156),a)
   h=U(.55,.87)
   m.rod((-.04,.02,.273),(x,y,h-.16),.013,'Bark',7,.006)
   for k in range(4):
    x1,y1=pol(U(.042,.187),a+U(-64,64),x,y);H=h+U(-.04,.14)
    m.rod((x,y,h-.17),(x1,y1,H),.006,'Twig',6,.0018)
    tuft(m,x1,y1,H-.013,U(.061,.124),[1,2,7,8,9,16],186,True,8,.93)
    for j in range(13):
     X,Y=pol(U(.012,.127),a+U(-152,152),x1,y1)
     l=U(.146,.68);l=min(l,H-U(.032,.122))
     c=U(0,7);dr=U(-.013,.01)
     P=lambda t:(X+(x1-X)*math.exp(-t*10)+t*.036+.012*sin(t*7+c),Y+(y1-Y)*math.exp(-t*10)+t*dr+.009*cos(t*8+c),H-l*t+.022*sin(t*4+c))
     for step in range(9):
      m.rod(P(step/9),P((step+1)/9),.00072,leaf(C([1,8,9,17])),3,.00049)
     for s in range(24):
      r=(s+.61)/24;p=P(r)
      a2=U(0,360)
      Q=(*pol(U(.008,.031),a2,*p[:2]),p[2]-U(.021,.064))
      lance(m,p,Q,U(.005,.0115),leaf(C([1,2,3,5,6,7,8,9,10,16,17,21])),.23)
def palm():
 with Mesh('palm','proto') as m:
  m.pillar(0,0,-.065,.028,.815,'Bark',12,.022)
  for j in range(27):m.pillar(0,0,.059+j*.0245,.0245,.018,'PalmTrunk',9,.029,a=j*21)
  for i in range(25):
   a=i*137.5;d=U(.073,.153);r=U(.114,.208)
   z=.677+i*.0041;dz=-.127+i*.0143
   p=(*pol(d,a),z+dz*.41)
   m.rod((0,0,z),p,.005,'Bamboo',5,.003)
   for j in range(23):
    q=a+(j-11)*4.71
    x,y=pol(r*U(.81,1.13),q,*p[:2])
    t=U(.31,.71)
    mid=(p[0]+(x-p[0])*t,p[1]+(y-p[1])*t,p[2]+dz*.47+.018)
    E=(x,y,p[2]+dz*.53-U(.024,.072))
    shade=leaf(C([0,1,2,6,8,17,25,27]) if i>5 else C([18,19,28,29]))
    w1=rot(0,.0067,q)
    m.face(shade,p,(mid[0]-w1[0],mid[1]-w1[1],mid[2]),(mid[0]+w1[0],mid[1]+w1[1],mid[2]-.003))
    m.face(shade,(mid[0]-w1[0],mid[1]-w1[1],mid[2]),E,(mid[0]+w1[0],mid[1]+w1[1],mid[2]-.003))
def blades(key,count,leaves,height=.32,radius=.27):
 with Mesh(key,'proto') as m:
  for i in range(count):
   a=U(0.,2*pi);r=radius*sqrt(rng.random())
   x,y=r*cos(a),r*sin(a)
   H=height*U(.39,1.29);L=U(.21,1.07)*H;W=U(.012,.033)*height/.6
   bend=U(.27,.98);phi=U(-pi,pi)
   ca,sa=cos(phi),sin(phi);col=leaf(C(leaves))
   def p(t,w):
    return (x+ca*L*t**1.43-sa*W*w*(1-t*.95),y+sa*L*t**1.43+ca*W*w*(1-t*.95),H*(1.4*t-bend*t*t)-.041)
   for j in range(5):
    m.face(col,p(j/5,-1),p((j+1)/5,-1),p((j+1)/5,1),p(j/5,1))
  if key=='reed':
   for j in range(13):
    x=U(-.24,.24);y=U(-.05,.22);h=U(.77,1.48);a=U(0,360)
    q=(*pol(U(.1,.4),a,x,y),h)
    m.rod((x,y,-.027),q,.006,'Bamboo',5,.002)
    for k in range(5):
     level=U(.22,.87)
     p=(x+(q[0]-x)*level,y+(q[1]-y)*level,h*level)
     t=(*pol(U(.21,.51),a+U(-179,179),*p[:2]),p[2]+U(-.11,.29))
     lance(m,p,t,.047,leaf(C([3,8,9,10,16,17,18,20,22])),1.41)
    if j%3==0:
     for u in range(61):
      angle=U(-.72,.72);c=U(.34,1)
      e=(*pol(.35*c,a+degrees(angle)*.48,*q[:2]),h+.186*c+.084*sin(c*pi)+U(-.042,.055))
      lance(m,q,e,.009,leaf(C([18,19,20,22])),2.)

def flowers():
 for i,mat in enumerate(['PetalGold','PetalGrape','PetalPearl','PetalCrimson','PetalCrimson']):
  with Mesh('flower'+str(i) if i<4 else 'salvia','proto') as m:
   if i<4:
    m.pillar(0,0,-.016,.075,.161,'Terracotta',16,.101)
    m.pillar(0,0,.14,.105,.023,'Clay',16,.107)
    m.pillar(0,0,.163,.098,.008,'Soil',14)
    h=.163;r=.103
   else:h=.017;r=.28
   for j in range(14 if i<4 else 37):
    x,y=pol(U(.15*r,.98*r),j*137.51)
    p=(x,y,h+U(.027,r*1.04))
    m.rod((0,0,h-.023),p,.0031,leaf(6),4,.0015)
    for k in range(7):
     e=(*pol(.066,51*k,x,y),p[2]+U(-.031,.066))
     lance(m,p,e,.046,leaf(C([0,1,2,7,8,16,26])),.29)
    if i==4 or j%3:
     radius=U(.023,.037) if i<4 else U(.042,.062)
     q=(p[0],p[1],p[2]+U(.041,.088))
     m.rod(p,q,.0027,leaf(1),4)
     for j2 in range(5):
      a=72*j2+U(-8,8)
      x1,y1=pol(radius*.74,a,*q[:2])
      m.orb(x1,y1,q[2]+U(-.005,.005),radius*.59,radius*.59,radius*.29,mat,6,3,.11)
     if i<4:m.pillar(x,y,q[2],.008,.009,'PetalGold' if i else 'Soil',7)
def herbs():
 # Short grass fans, coloured leaf tips and shaded basal blades
 with Mesh('shortgrass','proto') as m:
  for i in range(71):
   a=U(-pi,pi);t=.31*sqrt(rng.random());b=U(-pi,pi)
   x,y=cos(a)*t,sin(a)*t;z=U(.04,.159)
   dx,dy=sin(b),-cos(b);r=U(.003,.009);l=U(.022,.112)
   color=leaf(C([1,2,3,4,5,7,8,9,10,17,18,21,23]))
   m.face(color,(x+r*dx,y+r*dy,-.049),(x-r*dx,y-r*dy,-.043),(x+cos(b)*l,y+sin(b)*l,z))
 for idx,col in enumerate(([0,1,2,7,9,11,24,26],[6,7,8,9,10,16,17],[14,15,15,14,28,0],[24,25,26,11,27])):
  with Mesh('brush'+str(idx),'proto') as m:
   for j in range(13):
    x,y=pol(U(.03,.46),j*137.57)
    h=U(.53,1.)-hypot(x,y)*.49
    m.rod((.06*x,.06*y,-.09),(x,y,h),.021,'Bark',5,.008)
    tuft(m,x,y,h,.21+U(0,.14),col,69,True,7,.84)
def prototypes():
 tree('garden',[1,2,3,8,17],.93,3)
 for i,c in enumerate([[0,1,2,3,7,8],[6,7,8,9,10,11],[1,2,7,8,9,16]]):tree('avenue'+str(i),c,1.,3,True)
 topiary();willow();palm();flowers();herbs()
 blades('reed',89,[3,7,8,9,16,18,19,20,21],1.016,.26)
 blades('rush',76,[2,3,8,9,16,17,18,19,20,22,23],.69,.21)
 blades('meadow',76,[1,3,4,5,8,9,16,17,21],.142,.25)
 conifer('conifer')
 for i,c in enumerate([[0,1,2,6,7,11],[1,2,3,5,9,10],[0,6,7,24,25,26],[2,3,8,10,16,17,21],[1,2,7,8,9,23],[0,1,2,26,27,28],[2,7,8,11,17,30],[1,3,4,12,16],[1,2,3,6,7],[3,9,12,13,14]]):
  tree('wood'+str(i),c,U(.76,1.12),2)
 log('botanical prototypes')
def avenue():
 prototypes()
 for x,y,z,i,h in G.rt:
  k='avenue'+str(i%3) if x*x+y*y<245**2 else 'wood'+str(i%8)
  lat,r=rot(x,y,-45)
  if 176<-r<276 and abs(lat-3.25)<43.3:continue
  if (70<x<106 and 109<y<167) or (145<x<211 and -7<y<21):continue
  if (146<x<165 and 28<y<60) or (x*x+y*y<79**2 and y<0):continue
  if not (abs(x)<1192 and abs(y)<1192):continue
  if G.wmask[round(y)+G.size,round(x)+G.size] and not (280<-r<461 and abs(lat-3.25)<32):continue
  if not G.campus[round(y)+G.size,round(x)+G.size]:
   instance(k,x,y,z-.15,h,group='back/林荫')
  else:instance(k,x,y,z-.15,h,group='plants/行道树')
 log('tree alignments')


def plantbands():
 # Crown-coverage guide traced as ecological areas, not a copy of an aerial image.
 # 0 open city 1 park 2 urban edge 3 campus 4 grove 5 ridge 6 meadow 7 keep open
 band=np.zeros_like(G.mask)
 band[G.campus>0]=3
 def zone(index,pts):G.paint(band,polygon17(pts),index)
 zone(1,[(-140,574),(170,628),(420,890),(690,1788),(771,1954),(412,2150),(249,1511),(-140,1220)])
 zone(1,[(1461,1423),(1568,1272),(1742,1167),(1645,864),(1864,678),(2118,618),(2203,953),(2171,1437),(1913,2077),(1664,2212),(1366,1766)])
 zone(2,[(1776,646),(1832,452),(2041,351),(2185,598),(2193,1073),(2033,1146),(1976,872)])
 zone(2,[(927,354),(973,215),(1153,399),(1160,633),(1068,579)])
 zone(4,[(465,343),(633,280),(708,281),(788,305),(831,391),(868,517),(942,638),(996,695),(992,779),(946,834),(941,918),(913,1092),(923,1193),(840,1232),(785,1106),(761,1000),(689,813),(612,730),(603,777),(638,895),(560,992),(542,1136),(478,1107),(352,847),(197,670),(212,573),(284,501)])
 zone(5,[(178,598),(304,463),(452,366),(596,334),(740,313),(787,425),(825,579),(926,653),(960,772),(905,856),(871,961),(879,1089),(853,1147),(801,1002),(720,808),(619,693),(586,751),(632,896),(551,1009),(498,1123),(431,1038),(365,807),(297,708)])
 zone(4,[(832,836),(952,737),(1006,757),(961,826),(936,949),(992,974),(1046,979),(1096,1055),(982,1086),(959,1146),(967,1197),(920,1274),(838,1180)])
 zone(4,[(539,1092),(664,1151),(777,1210),(863,1212),(973,1358),(1017,1412),(1179,1406),(1223,1455),(1311,1643),(1324,1705),(1196,1754),(1127,1578),(900,1576),(773,1593),(677,1648),(591,1506),(586,1326),(510,1211)])
 zone(5,[(628,1187),(768,1218),(864,1252),(911,1361),(994,1411),(1001,1470),(865,1496),(740,1557),(677,1570),(628,1477),(637,1342),(588,1248)])
 zone(4,[(1267,1135),(1346,1132),(1503,1152),(1598,1178),(1542,1314),(1467,1502),(1413,1568),(1201,1386),(1148,1431),(1098,1404),(1110,1354),(1176,1311),(1224,1305)])
 zone(4,[(1261,1011),(1335,967),(1488,951),(1578,878),(1629,1021),(1670,1100),(1540,1132),(1363,1105),(1328,1084)])
 zone(5,[(1337,1425),(1410,1317),(1485,1317),(1450,1440),(1407,1485)])
 zone(2,[(1821,1646),(2113,1558),(2196,2023),(1901,2038),(1719,1874)])
 zone(4,[(1113,719),(1190,685),(1206,701),(1112,836),(1101,878),(1124,967),(1033,952),(1044,829)])
 zone(6,[(456,465),(491,421),(563,452),(616,543),(582,587),(527,635),(471,605)])
 zone(6,[(732,1537),(805,1514),(954,1477),(1007,1579),(788,1610)])
 zone(6,[(1274,757),(1398,749),(1416,847),(1262,853)])
 zone(6,[(1614,1146),(1736,1088),(1770,1169),(1647,1263),(1609,1252)])
 zone(6,[(972,1225),(1032,1232),(1024,1309),(967,1303)])
 zone(7,[(1080,1271),(1157,1201),(1172,1265),(1127,1316)])
 zone(7,[(974,1280),(1008,1280),(1008,1302),(974,1302)])
 # The visible lawn and terrace are handled by explicit plantings.
 G.clear(*axis(0,222.),91.,100.,45.)
 G.clear(*axis(0,483.),95.,67.,45.)
 G.clear(*axis(0,368.),58.,167.,45.)
 G.clear(*axis(0,532.),57.,51.,45.)
 G.clear(155.,15.,13.6,140.)
 for p in manifest:
  if p['group']=='future':continue
  G.clear(p['x'],p['y'],p['width']+5.,p['depth']+5.,p['angle'])
 return band
def named_groups():
 # Library backdrop, high canopy and shrub understory around the main paths.
 for x,y,h in [
 (-43.5,-40.1,21.5),(-52.1,-47.7,21.8),(-31.7,-50.6,18.6),(-61.2,-56.4,20.4),(-49,-39,16.8),(-43,-46.7,15.4),(-36,-54,11.86),(-30,-57,14.5),(-25,-66,10.3),
 (-49,-68,15.5),(-51,-74,15.6),(-31,-71,11.62),(-36,-64,18.7),(-54,-52,18.7),
 (-65,-54,18.7),(-64,-38,16.2),(-59,-14,18.4),(-67,-11,13.9),(-80,4,19.8),
 (-72,42,16.6),(-87,-8,17.1),(-69,20,17.6),(-62,-28,15.6),(-73,-22,16.3),
 (-52,-28,13.1),(-70,-69,16.8),(-81,-69,14.3),(-77,-57,19.6),
 (29.9,-103.4,9.6),(35.26,-110.4,10.7),(30.13,-119.86,9.15),(28.22,-91.1,7.31),
 (69.9,63.73,13.8),(70.01,74.11,11.23),(71.8,85.32,10.1),(75.8,92.96,14.5),
 (29.39,78.8,13.7),(37.35,87.74,11.35),(22.79,93.91,11.66),(39.3,99.3,12.8),
 (134.,100.87,9.72),(139.7,100.02,11.74),(147.3,90.19,12.11),(142.1,91.8,8.9),
 (23.42,63.27,9.86),(28.51,72.06,11.72),(41.49,73.65,12.91)]:
  if G.roadmask[round(y)+1200,round(x)+1200] or G.wmask[round(y)+1200,round(x)+1200]:continue
  instance(C(['tree_B','tree_A','garden']),x,y,G.sample(x,y)-.16,h,group='plants/环湖乔木')
 # Tall shade trees, osmanthus and garden hedges at the entrances.
 for sign in [-1,1]:
  for k in range(28):
   r=300.3+k*5.45
   if abs(r-369)<7:continue
   x,y=axis(sign*U(27.87,30.44),r+U(-1.4,1.4))
   instance('tree_B' if k%3 else 'tree_A',x,y,G.sample(x,y)-.26,U(8.31,12.81),group='plants/门区林带')
   for j in range(9):
    p,q=axis(sign*U(24.8,28.6),r+U(-2.97,2.97))
    z=G.sample(p,q)
    if z>-.81:instance(C(['brush0','brush1','brush3','brush2']),p,q,z-.052,U(.8,2.85),group='plants/门区林带')
  for r in [460.4,466.6,471.9,476.5,479.4,485.2,492.2,494.6,501.85,506.3,509.8]:
   x,y=axis(sign*U(42.6,45.16),r)
   instance(C(['tree_A','tree_B','avenue0']),x,y,G.sample(x,y)-.16,U(8.12,14.2),group='plants/门区林带')
  for k in range(4):
   for j in range(8):
    r=199+k*19.5+U(-2.8,2.3);x,y=axis(sign*U(46.3,58.2),r+U(-7.5,7.5))
    if G.isfree(x,y,.87):instance(C(['tree_B','tree_A','garden','avenue1']),x,y,G.sample(x,y)-.13,U(6.12,13.21),group='plants/环湖乔木')
 # Water margin at the quieter northern bend and southern bay
 for i,coords in enumerate([[(35,-106),(37,-119),(37,-128),(43,-134),(54,-139),(72,-144),(85,-148)],
    [(166,-63),(168,-74),(166,-85),(162,-99),(153,-111)],
    [(31,58),(31,81),(41,97),(58,105),(78,98),(100,101),(118,105),(135,101),(148,88)]]):
  for j,(x,y) in enumerate(smoothline(coords,1.78)):
   if G.wmask[round(y)+1200,round(x)+1200] or G.roadmask[round(y)+1200,round(x)+1200]:continue
   if j%6==1:
    instance('willow' if j%18==1 else C(['tree_A','tree_B','garden']),x,y,G.sample(x,y)-.12,U(5.3,9.9),group='plants/环湖乔木')
   else:instance(C(['brush0','shrubB','shrubC','brush3']),x,y,G.sample(x,y)-.12,U(1.25,3.04),group='plants/环湖乔木')


def distant_types():
 # Lightweight crowns beyond the campus to avoid a hard edge to the distant canopy.
 for i,shades in enumerate([[0,1,2,6,7],[1,2,3,5,8,9],[0,6,7,24,25],[2,3,8,9,10],[1,6,7,25,26,27],[1,2,7,8,9,17]]):
  with Mesh('ridge'+str(i),'proto') as m:
   m.pillar(0,0,-.139,.024,.77,'Twig',6,.01)
   for j in range(9):
    a=j*137.51+U(-21,23);h=U(.47,.77) if j!=8 else .809
    x,y=pol(U(.11,.246),a) if j!=8 else (0.,0.)
    r=U(.149,.237)
    m.rod((0,0,.28),(x,y,h),.012,'Twig',4,.004)
    m.orb(x,y,h,r*.98,r,h*.29,leaf(C(shades)),7,5,.29)
    for l in range(6):
     p=pol(r*U(.7,.96),l*60+U(-30,30),x,y)
     m.orb(*p,h+U(-.04,.123),r*.41,r*.43,r*.53,leaf(C(shades)),5,3,.32)
def forest(band):
 g=np.random.default_rng(9955);n=G.size
 occupied=np.zeros_like(G.mask)
 for (key,collection),ls in instances.items():
  if not key.startswith(('tree_','wood','avenue','palm','willow','garden','topiary')):continue
  for x,y,_,w,d,h,a in ls:
   cv2.circle(occupied,(round(x)+n,round(y)+n),round(max(w,d)*.29)+1,255,-1)
 G.avail[occupied!=0]=0
 t=5.13
 y,x=np.mgrid[-1189:1190:t,-1189:1190:t].reshape(2,-1)
 x+=g.uniform(-.39*t,.39*t,len(x));y+=g.uniform(-.4*t,.4*t,len(y))
 I=(np.rint(y).astype(int)+n,np.rint(x).astype(int)+n)
 typ=band[I];d=G.avail[I]
 def field(size):
  a=g.standard_normal((size,size),dtype='f')
  return cv2.resize(a,(n*2+1,n*2+1),interpolation=cv2.INTER_CUBIC)[I]
 noise=field(33)*.054+field(109)*.112
 density=np.array([.062,.161,.297,.306,.588,.845,.022,0])[typ]
 density*=np.maximum(.26,1+noise*np.where(typ==5,1.,3.))
 sel=(d>1.63)&(g.random(len(x))<density)
 count=over=0
 for k in np.flatnonzero(sel):
  X,Y=x[k],y[k];a=typ[k];Z=G.sample(X,Y)
  inside=G.campus[I[0][k],I[1][k]]>0
  dist=hypot(X,Y)
  H=U(7.7,14.2) if a in (0,1,3) else U(10.7,18.74) if a in (4,5) else U(6.1,13.5)
  if d[k]<3.1:H*=.721
  h=H*(1+.31*noise[k])
  wide=h*U(.88,1.16)
  if not inside:
   k1='ridge'+str(rng.randrange(6))
   group='back/山林简模'
   over+=1
  else:
   group='plants/山林' if a in (4,5) else 'plants/校园成片林'
   j=rng.choices(range(10),[13,11,15,7,13,12,9,5,13,2])[0]
   k1='wood'+str(j)
   if rng.random()<.053:k1='conifer';wide*=1.1;h*=1.22
   elif dist<220 and rng.random()<.238:
    if rng.random()<.38 and count<140:
     k1=C(['tree_B','tree_A']);count+=1
    else:k1='avenue'+str(j%3)
  instance(k1,X,Y,Z-.19,(wide,wide*U(.86,1.11),h),group=group)
  if inside and (a==3 or rng.random()<.19):
   if dist>260 and rng.random()>.67:continue
   for j in range(rng.randint(1,3)):
    xx,yy=pol(U(.64,3.97),U(0,360),X,Y)
    if not G.isfree(xx,yy,.9):continue
    k2=C(['brush0','brush1','brush3','brush0','brush1','brush2','shrubC'])
    r=U(1.06,3.19)
    instance(k2,xx,yy,G.sample(xx,yy)-.061,(r,r,r*.78),group='plants/林缘灌木')
 log('tree cover',len(np.flatnonzero(sel)),over,'outer')
def understory():
 # Aquatic edging broken where paths and bridge abutments meet the bank.
 for i,(nm,coords,z,mt) in enumerate(G.LAKES[:18]):
  if i in (15,16):continue
  for j,(x,y) in enumerate(smoothline(coords,.78,True)):
   if i==0:
    lateral,r=rot(x,y,-45)
    if 74<hypot(x,y)<86 and -4<degrees(atan2(y,x))<63.4:continue
    if (x<95 and y<0 and x>0 and y>-100) or (abs(lateral-3.25)<21 and -r>160):continue
    if 154<x<165 and 3<y<18:continue
   if G.roadmask[round(y)+1200,round(x)+1200]:continue
   prob=.56+.21*cos(j*.13)+.29*sin(j*.37)
   if rng.random()>prob:continue
   z0=G.sample(x,y)
   if z0<z-.55 or z0>z+.54:continue
   k=U(.36,1.12)
   if i not in (0,1):k*=1.38
   instance('rush' if rng.random()<.91 else 'reed',x,y,max(z-.16,z0-.05),k,group='plants/水岸草丛')
 # Final emergent planting, constrained by the true cut created by each plane.
 water_rng=random.Random(67118)
 for i,arr in enumerate(G.waterline):
  if i in (15,16) or i>=18:continue
  W=G.LAKES[i][2]
  for j,(x,y) in enumerate(arr):
   if i==0:
    lat,long=rot(x,y,-45)
    if 74<hypot(x,y)<86 and -4<degrees(atan2(y,x))<63.4:continue
    if (x>6 and y<-.1 and x<93 and y>-95) or (abs(lat-3.25)<24 and -long>153):continue
    if 151<x<167 and -12<y<60:continue
   if i==1:
    if abs(x+80.36)<18 and abs(y-319)<1.5:continue
    prob=.91+.108*sin(j*.151)
   else:prob=.375+.281*sin(j*.144)+.17*cos(j*.321)
   if water_rng.random()>prob:continue
   yi=round(y)+G.size;xi=round(x)+G.size
   if G.roadmask[yi,xi]:continue
   h=G.sample(x,y)
   if abs(h-W)>.15:continue
   if i==1 or i==3 or i==5:
    k=water_rng.uniform(.63,1.51)
    kind=water_rng.choice(['rush','reed','reed','rush','rush'])
   else:
    k=water_rng.uniform(.68,1.69);kind=water_rng.choice(['rush','rush','rush','rush','reed'])
   instance(kind,x,y,W-.066,k,water_rng.uniform(0,360),group='plants/水生植物')
   if i==1:
    for _ in range(3):
     X=x+water_rng.uniform(-1.73,1.73);Y=y+water_rng.uniform(-1.69,1.69);t=G.sample(X,Y)
     if W-.27<t<W+.42 and not G.roadmask[round(Y)+1200,round(X)+1200]:
      instance('rush',X,Y,t-.03,water_rng.uniform(.71,1.68),water_rng.uniform(0,360),group='plants/水生植物')
 # clipped planting at road corners and around the approaches to buildings
 for k,(x,y,z,j,h) in enumerate(G.rt):
  if not (-530<x<715 and -620<y<832):continue
  if k%3:continue
  if x*x+y*y<216**2 and x>0:continue
  if not G.campus[round(y)+1200,round(x)+1200]:continue
  for i in range(6):
   X,Y=pol(U(1.71,4.39),i*60+U(-21,31),x,y)
   if not G.isfree(X,Y,.39):continue
   instance(C(['brush0','brush1','brush3','shrubC']),X,Y,G.sample(X,Y)-.09,U(.71,1.82),group='plants/林缘灌木')
def build():
 avenue();distant_types()
 band=plantbands();G.avail=road_sdf(G.mask)
 named_groups();forest(band);understory()
 log('landscape')

