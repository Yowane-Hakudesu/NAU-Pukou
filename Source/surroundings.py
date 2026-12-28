"""Pukou context, deliberately simplified beyond the school boundary.
No off-site parcel or building is represented as an individually surveyed structure.
"""
from terrain import *
rr=random.Random(5312);U=rr.uniform;C=rr.choice
def west():
 # Linear city park to the west, ponds, creek and north district street network
 G.lake('外围 · 西侧林塘',polygon17([(461,866),(481,839),(511,844),(514,905),(490,974),(474,1032),(451,1059),(438,997),(454,937)]),6.53,'Pond',13.)
 G.lake('外围 · 公园水面',polygon17([(90,907),(146,938),(198,972),(199,1005),(244,1056),(250,1136),(226,1174),(196,1184),(131,1168),(96,1147),(115,1098),(89,1075),(113,1036),(127,1001),(101,993)]),-1.88,'Pond',13.)
 q=smoothline(polygon17([(236,1192),(245,1208),(261,1255),(307,1295),(358,1345),(384,1408),(422,1425),(435,1466),(442,1538),(426,1604),(452,1673),(408,1764),(450,1817),(469,1846)]),4)
 G.lake('外围 · 溪涧',list(LineString(q).buffer(6.3).exterior.coords),-2.2,'Pond',13.,True)
 for k,path,w in [
  ('北侧',[(0,548),(128,637),(272,716)],17.1),
  ('西北',[(0,400),(70,225),(157,34),(185,11)],13.4),
  ('北苑',[(424,9),(535,126),(653,278)],12.2),
  ('北苑西',[(900,0),(968,145),(1012,218),(1109,380),(1162,465),(1151,622)],10.8),
  ('东北',[(1706,0),(1730,175),(1774,304),(1846,377),(1887,638),(1928,878),(2023,1096),(2167,1428)],18.3),
  ('东侧',[(2039,1001),(2111,975),(2192,943)],22.),
  ('西南',[(0,1164),(122,1281),(236,1415),(308,1595),(307,1845),(326,2194)],12.2),
  ('南侧',[(1366,1771),(1525,2027),(1655,2228)],19.9),
  ('东南片区',[(1491,1485),(1623,1618),(1728,1774),(1945,1999)],10.),
  ('南园',[(742,1870),(1024,1851),(1094,1830),(1191,1786)],7.25),
  ('东南',[(1565,1318),(1681,1249),(1752,1241),(1781,1304),(1811,1389),(1859,1461),(1925,1570),(1987,1736)],8.2)]:
  G.road('城市背景 · '+k,polygon17(path),w,'hwy',True,False,w>15,w>14)
def blocktypes():
 # Lightweight balcony, rooftop housing and ribbon fenestration at neighbourhood scale.
 opts=[(6,'CityB'),(6,'CityA'),(7,'CityRed'),(8,'CityA'),(11,'CityB'),(15,'CityC'),(18,'CityA'),(5,'LightWall'),(4,'CityA'),(23,'CityB'),(7,'CityC')]
 for i,(levels,color) in enumerate(opts):
  with Mesh('context'+str(i),'proto') as m:
   H=levels*3.14
   m.box(0,0,-7,61,15.9,H+7,color)
   m.box(0,0,H,61.6,16.7,.51,'CityEdge')
   if levels<=8:
    m.roof(0,0,H+.51,61.86,16.93,2.8,'CityRoof' if i not in (2,10) else 'CityClay')
   else:
    m.box(0,0,H+.51,60.81,15.7,.11,'RoofFelt')
   for x in [-19.,1.,21.]:
    m.box(x,5.51,-.17,4.41,6.86,H+2.08,'CityEdge' if i%2 else color)
    m.box(x,5.51,H+1.88,4.86,7.24,.52,'CityRoof')
    m.box(x,8.999,1.2,1.22,.135,H-.28,'CityGlass')
    m.box(x,-7.96,-.33,8.21,1.7,H+.44,color)
   for j in range(levels):
    z=j*3.14
    m.box(0,0,z+.856,59.68,16.05,1.71,'CityGlass')
    for k,x in enumerate([-19.,1.,21.]):
     m.box(x,-8.861,z+.87,7.81,.12,1.62,rr.choice(['CityGlass']*14+['CityWindow']))
    m.box(0,-8.6,z+.14,56.,.61,.17,'CityEdge')
   for k in range(15):
    m.box(k*4.08-28.56,0,-.11,1.01,16.52,H+.15,color)
   for sign in [-1,1]:
    m.box(30.53*sign,-1.,.9,.116,2.,H-1.39,'CityGlass')
 return opts
def city():
 opts=blocktypes()
 # block centre, extents, local angle, storey family. Aligned by neighbourhood.
 zones=[
 (1170,85,338,233,14,[0,1,2,3]),(1168,251,303,157,17,[0,1,3]),
 (1286,372,301,183,17,[0,1,3]),(1317,503,314,198,10,[0,1,2]),
 (1313,587,320,157,-2,[0,1,3,4]),(1336,656,251,82,-14,[1,3]),
 (1449,481,84,422,21,[3,2,1]),(1563,281,251,602,18,[0,1,2,3]),
 (1645,187,221,374,9,[1,3,7]),(1614,569,216,293,18,[0,1,3]),
 (1502,43,236,163,23,[0,3,1]),(1867,151,192,353,20,[1,3,2,1]),
 (2070,281,294,635,11,[0,3,7,2]),(2143,614,203,138,-7,[1,3]),
 (318,185,341,381,30,[2,3,1,10]),(153,366,245,404,2,[0,2,2,3]),
 (557,112,154,183,-51,[5,6,4]),(822,77,231,208,11,[3,4,3,0]),
 (1021,454,137,293,14,[1,7,8]),(1899,1036,166,207,23,[3,4,6]),
 (2001,874,99,376,-67,[2,7,3]),(899,1907,285,168,4,[2,0,1]),
 (1094,1829,317,94,6,[0,1,2]),(961,1976,320,95,28,[7,2,3]),
 (1293,2051,417,392,6,[0,2,1]),(1048,2141,295,188,19,[2,10,3]),
 (905,2201,303,137,25,[3,0,4]),(255,1836,351,232,15,[2,3,1]),
 (410,1746,119,261,-8,[5,6,4]),(551,1826,136,160,-57,[7,8]),
 (124,1662,214,179,9,[1,3,7]),(53,1441,118,346,0,[4,5,4]),
 (2100,1727,147,213,31,[5,6,9]),(1610,1431,184,154,42,[8,7]),
 (1682,1622,153,221,33,[7,8]),(1562,1593,119,121,-35,[7,8])]
 count=0;occupied=np.bitwise_or(G.mask,G.campus)
 # Also protect objects outside of the campus polygon and the sports areas.
 for u,v,w,h,a in [(1724,1357,111.,190.,32),(724,181,94.,147.,35)]:G.paint(occupied,rect(*pos(u,v),w,h,a))
 for u,v,W,D,a,styles in zones:
  origin=pos(u,v)
  rows=max(1,round(D/38));cols=max(1,round(W/77.5))
  for j in range(rows):
   for i in range(cols):
    id=C(styles);sx=U(.81,1.11)*min(1.2,(W/cols-4)/61.);sy=U(.86,1.13)
    w=61*sx;d=18.2*sy;A=a+U(-1.18,1.18)
    x,y=at(*origin,a,(i+.5-cols*.5)*(W/cols)+U(-3.,3.),(j+.5-rows*.5)*(D/rows)+U(-2.44,2.44))
    if max(abs(x),abs(y))>1145:continue
    p=rect(x,y,w+5.2,d+4.2,A)
    area=Polygon(p)
    xx,yy=np.asarray(p).T
    off=np.array([int(xx.min()-2),int(yy.min()-2)])
    reg=np.zeros((int(yy.max()-off[1]+4),int(xx.max()-off[0]+4)),'uint8')
    cv2.fillConvexPoly(reg,np.rint((np.array(p)-off)).astype('i'),255)
    ii,jj=off+G.size;h,l=reg.shape
    crop=occupied[jj:jj+h,ii:ii+l]
    if crop.shape!=reg.shape or np.sum((crop&reg)>0)>4:continue
    if not area.is_valid:continue
    crop|=reg
    z=G.sample(x,y)
    if np.max(abs(G.sample(xx,yy)-z))>9.:continue
    G.clear(x,y,w+1.18,d+1.14,A)
    G.patch(x,y,w+.7,d+.7,A,z,4.43)
    instance('context'+str(id),x,y,z,(sx,sy,U(.941,1.06)),A,'back/居住区 · 简模')
    count+=1
 log('neighbourhood buildings',count)
def offsite_tracks():
 for u,v,a,scale in [(1726,1354,30,.93),(726,181,34,.67)]:
  x,y=pos(u,v);z=G.sample(x,y)
  G.patch(x,y,90*scale,167*scale,a,z,9.)
  G.clear(x,y,94*scale,175*scale,a)
  with Mesh('外围 · 学校运动场','back/城市配景',(x,y,z,a)) as m:
   def oval(r):return ring(r,0,180,24,0,39*scale)+ring(r,180,360,24,0,-39*scale)
   m.prism(oval(44*scale),-1.,1.21,'Track')
   m.prism(oval(35*scale),.19,.047,'Pitch1')
   for j in range(8):
    p=oval((35.+j*1.21)*scale)
    m.line([(*q,.241)for q in p+[p[0]]],.074,.015,'Line')
   for j in range(12):m.tile(0,(j-5.5)*8.42*scale,.239,55*scale,8.4*scale,'Pitch0' if j%2 else 'Pitch1')
   m.line([(*q,.268)for q in rect(0,0,54*scale,101*scale)+rect(0,0,54*scale,101*scale)[:1]],.19,.042,'Line')
   m.tile(0,0,.262,55*scale,.19,'Line')
def build():
 west();city();offsite_tracks()

