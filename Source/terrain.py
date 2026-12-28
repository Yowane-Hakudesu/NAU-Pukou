"""Pukou ground. Blend a 30 m landscape with locally graded site platforms.
All modelling surfaces, waterlines and plant exclusions share the same XY frame.
"""
from geom import *
import cv2,shapely
from shapely.geometry import Point,Polygon,LineString,MultiPoint
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates,distance_transform_edt
from scipy.interpolate import CubicSpline
from scipy.spatial import Delaunay
from scipy.special import expit
cv2.setNumThreads(2)
def axis(u,r):return rot(u+3.25,-r,45)
def pos19(u,v):return (u-764)*S/4,(612-v)*S/4
def polygon17(pts):return [pos(x,y) for x,y in pts]
def smoothline(P,step=2.,closed=False):
 P=np.asarray(P,dtype=float)
 if closed and np.linalg.norm(P[-1]-P[0])>.001:P=np.vstack([P,P[0]])
 delta=np.hypot(*np.diff(P,axis=0).T)
 if np.min(delta)<.001:
  P=P[np.r_[True,delta>.001]];delta=np.hypot(*np.diff(P,axis=0).T)
 t=np.r_[0,np.cumsum(delta)]
 s=CubicSpline(t,P,bc_type='periodic' if closed else 'natural')
 return s(np.linspace(0,t[-1],max(4,int(t[-1]/step)+1),endpoint=not closed))
def ease(t):
 t=np.clip(t,0,1)
 return t*t*(3.-2*t)
def road_sdf(arr):return cv2.distanceTransform((arr==0).astype('uint8'),cv2.DIST_L2,5)
def dem(x,y):
 return cv2.remap(G.far,((x-G.x0)*3600/94409).astype('f'),((G.y0-y)*3600/110890).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
class G:
 size=1200
 LAKES=[]
 morepoints=[]
 no_tree=[]
 flat=[]
 roads=[]
 rt=[]
 exterior=polygon17([(495,351),(588,302),(647,285),(766,270),(841,282),(867,306),(963,440),(1070,588),(1117,640),(1225,683),(1400,734),(1569,752),(1600,820),(1690,1006),(1781,1171),(1540,1327),(1478,1497),(1399,1661),(1358,1712),(1274,1761),(1052,1781),(725,1804),(638,1601),(572,1401),(485,1235),(504,1156),(546,1089),(554,1035),(550,974),(567,918),(589,862),(586,807),(541,729),(515,626)])
 boundary=Polygon(exterior).buffer(1.)
 @staticmethod
 def starts():
  z=np.load(ROOT/'Source'/'hills.npz')
  G.x0=float(z['x0']);G.y0=float(z['y0'])
  G.far=gaussian_filter(z['h']-20.,.63)
  a=np.arange(-G.size,G.size+1,dtype='f')
  X,Y=np.meshgrid(a,a)
  G.grid=dem(X,Y)
  # Remove canopy and roof artefacts at the modelling site. Preserve the ridge line.
  G.grid-=np.where(G.grid>10,5.51,2.4)*ease((1340-np.maximum(abs(X),abs(Y)))/400)
  G.grid=cv2.GaussianBlur(G.grid,(31,31),7.)
  # Transition to the actual grade controls on the low central terrace.
  val=ease((X+214)/124)*ease((342-X)/136)*ease((Y+317)/121)*ease((581-Y)/245)
  bias=1.62-.0022*X+.0015*Y
  G.grid+=val*(bias-G.grid)
  G.mask=np.zeros_like(G.grid,'uint8')
  G.roadmask=np.zeros_like(G.grid,'uint8')
  G.wmask=np.zeros_like(G.grid,'uint8')
  G.campus=np.zeros_like(G.grid,'uint8')
  G.paint(G.campus,G.exterior,255)
  G.shapes=[]
  # West ridge and southern low hill
  for u,v,z,r1,r2 in [(689,498,24,95,190),(614,616,25,70,167),(850,850,22,54,122),
   (817,1027,16,24,93),(697,1324,19,35,143),(815,1463,15,68,145),(978,1480,10,69,128),
   (1138,1511,9,94,137),(1388,1125,9.12,65,105),(1360,1265,6,40,86),
   (1306,1099,4,26,53),(1460,991,2.56,161,279),(1618,925,1.68,61,123),(866,386,6.96,55,81)]:
   x,y=pos(u,v)
   G.disc(x,y,r1,z,r2-r1)
  # The bare regional terrain has an artificial trough along the east shore of
  # the southern boulevard. Blend into the raised asphalt and orchard earth.
  lateral=(X+Y)*.7071067812-3.25
  station=(X-Y)*.7071067812
  low=ease((146-np.abs(lateral))/38)*ease((station-218)/48)*ease((562-station)/48)
  fill=-.43+.0081*np.maximum(0.,lateral-22.)+.42*np.exp(-((station-318.)/67)**2)
  G.grid+=low*np.maximum(0.,fill-G.grid)
 @staticmethod
 def paint(img,poly,value=255):
  pts=np.rint(np.asarray(poly)[:,:2]+G.size).astype('i')
  cv2.fillPoly(img,[pts],value)
 @staticmethod
 def protect(poly):
  G.paint(G.mask,poly)
  G.no_tree.append(poly)
 @staticmethod
 def clear(x,y,w,d,a=0):
  G.protect(rect(x,y,w,d,a))
 @staticmethod
 def cell(x,y,rx,ry):
  i0=max(0,int(np.floor(x-rx+G.size)));i1=min(2*G.size+1,int(np.ceil(x+rx+G.size)+1))
  j0=max(0,int(np.floor(y-ry+G.size)));j1=min(2*G.size+1,int(np.ceil(y+ry+G.size)+1))
  Y,X=np.mgrid[j0:j1,i0:i1].astype('f')-G.size
  return X,Y,np.s_[j0:j1,i0:i1]
 @staticmethod
 def disc(x,y,r,z,fade=9):
  X,Y,k=G.cell(x,y,r+fade,r+fade)
  w=ease(1-(np.hypot(X-x,Y-y)-r)/fade)
  G.grid[k]+=w*(z-G.grid[k])
 @staticmethod
 def patch(x,y,w,d,a,z,fade=11):
  c,s=cos(radians(a)),sin(radians(a))
  X,Y,k=G.cell(x,y,abs(w*c/2)+abs(d*s/2)+fade,abs(w*s/2)+abs(d*c/2)+fade)
  dx=np.maximum(0,abs((X-x)*c+(Y-y)*s)-w/2)
  dy=np.maximum(0,abs((Y-y)*c-(X-x)*s)-d/2)
  t=ease(1-np.hypot(dx,dy)/fade)
  G.grid[k]+=t*(z-G.grid[k])
 @staticmethod
 def sample(x,y):
  if np.isscalar(x):
   u=x+G.size;v=y+G.size;i=int(u);j=int(v)
   if not (0<=i<G.size*2 and 0<=j<G.size*2):return -1.
   p=u-i;q=v-j
   return float((G.grid[j,i]*(1-p)+G.grid[j,i+1]*p)*(1-q)+(G.grid[j+1,i]*(1-p)+G.grid[j+1,i+1]*p)*q)
  return map_coordinates(G.grid,[np.asarray(y)+G.size,np.asarray(x)+G.size],order=1,mode='nearest')
 @staticmethod
 def pix17(u,v):return G.sample(*pos(u,v))
 @staticmethod
 def isfree(x,y,dist=0):
  i=round(x)+G.size;j=round(y)+G.size
  return 0<i<2*G.size and 0<j<2*G.size and G.avail[j,i]>dist
 @staticmethod
 def lake(name,points,z=0,material='Pond',fade=13,sharp=False,main=False):
  P=np.asarray(points) if sharp else smoothline(points,1.22 if main else 2.19,True)
  poly=Polygon(P).buffer(0)
  if poly.geom_type!='Polygon':poly=max(poly.geoms,key=lambda q:q.area)
  coords=list(poly.exterior.coords)[:-1]
  G.LAKES.append((name,coords,z,material))
  G.paint(G.mask,coords);G.paint(G.wmask,coords)
  x0,y0,x1,y1=poly.bounds
  X,Y,k=G.cell((x1+x0)/2,(y1+y0)/2,(x1-x0)/2+fade+3,(y1-y0)/2+fade+3)
  # Work on a high-resolution signed distance field for clean shore profiles
  step=3
  A=np.zeros((X.shape[0]*step,X.shape[1]*step),'uint8')
  cv2.fillPoly(A,[np.rint((np.asarray(coords)-np.array([X[0,0],Y[0,0]]))*step).astype('i')],255)
  d=(road_sdf(A)-road_sdf(255-A))[::step,::step]/step
  d=cv2.GaussianBlur(d,(5,5),.77)
  t=ease(1-np.clip(d,0,None)/fade)
  dest=z+np.clip(d*.312,-1.83,1.16)
  G.grid[k]+=t*(dest-G.grid[k])
  G.morepoints+=[np.asarray(coords)[::2]]
  # Slight extension below ground, to eliminate sub-pixel slits in the coastline.
  lake=poly.buffer(1.9,quad_segs=3).simplify(.078)
  with Mesh(name,'back/城市水面' if name.startswith('外围') or name in ('西南公园外池','东侧水塘') else 'water') as m:
   m.prism(list(lake.exterior.coords),z,0,material)
 @staticmethod
 def water():
  main=[(915,333),(915,255),(946,232),(994,229),(1068,245),(1212,221),(1297,256),(1340,313),(1335,450),(1357,554),(1397,691),(1404,866),(1405,1027),(1338,1094),(1240,1198),(1206,1229),(1148,1230),(1125,1189),(965,1172),(884,1112),(905,1023),(943,897),(1023,835),(1077,772),(1090,690),(1083,636),(1071,520),(1032,446),(982,385)]
  G.lake('润泽湖 · 主水面',[pos19(u,v)for u,v in main],0,'Water',10,main=True)
  specs=[
   ('半霞池',1.97,[(905,782),(924,779),(940,777),(949,795),(949,828),(950,852),(956,858),(958,869),(966,875),(966,918),(970,929),(1003,932),(1018,942),(1005,962),(984,967),(948,966),(934,955),(936,925),(945,892),(945,881),(937,863),(934,851),(925,841),(909,819),(897,800)]),
   ('润园西侧水塘',1.21,[(1032,784),(1081,791),(1109,807),(1100,839),(1067,846),(1049,824)]),
   ('点曦池 · 竞慧楼西侧',1.15,[(1004,1005),(1025,1009),(1032,1038),(1027,1053),(1006,1047),(996,1027)]),
   ('竞慧东侧水塘',.78,[(1188,1016),(1211,1020),(1245,1041),(1222,1052),(1189,1040)]),
   ('澄园北池',16.8,[(645,1293),(666,1294),(671,1331),(653,1336),(641,1311)]),
   ('澄园南池',12.64,[(619,1443),(641,1431),(656,1446),(668,1503),(636,1512),(625,1498)]),
   ('西南林池',11.2,[(645,1544),(677,1535),(683,1558),(661,1579),(640,1560)]),
   ('研修区北池 · 雁度塘位置推定',8.63,[(895.71,1562.71),(911.7,1554.13),(929.41,1554.26),(939.94,1550.49),(950.6,1554.83),(962.03,1567.6),(959.57,1576.12),(944.56,1581.27),(918.41,1586.15),(898.31,1589.83),(894.33,1583.57)]),
   ('门前水系 · 西北',-.93,[(1189,1419),(1196,1405),(1231,1422),(1268,1460),(1243,1483),(1214,1479)]),
   ('门前水系 · 东北',-.83,[(1288.34,1323.4),(1300.26,1300.49),(1308.32,1300.15),(1314.03,1320),(1322.18,1324.47),(1331.5,1349.89),(1332.2,1377.4),(1331.74,1391.15),(1315.71,1391.01),(1303.25,1378.7),(1290.22,1374.31),(1274.73,1357.61),(1280.87,1334.44)]),
   ('门前水系 · 西南',-1.17,[(1256,1502),(1286,1479),(1328,1510),(1359,1553),(1346,1616),(1314,1624),(1285,1593)]),
   ('门前水系 · 东南',-1.17,[(1333,1432),(1368,1409),(1394,1439),(1403,1494),(1387,1496),(1352,1464)]),
   ('进湖 · 浚园双湖之一',4.38,[(1404,1276),(1431,1275),(1443,1293),(1420,1310),(1396,1292)]),
   ('退湖 · 浚园双湖之二',2.68,[(1379,1315),(1414,1319),(1422,1350),(1384,1353)]),
   ('西南公园外池',7.15,[(515,1885),(579,1865),(625,1887),(626,1960),(536,1990),(490,1934)]),
   ('东侧水塘',-3.13,[(1808,1287),(1864,1251),(1911,1275),(1949,1371),(1917,1425),(1887,1449),(1822,1365)])]
  pools={
   '门前水系 · 西北':[(-67,277),(-59,312),(-53,332),(-49,359),(-47,378),(-57,387),(-77,364),(-93,330),(-99,303),(-89,266),(-73,263)],
   '门前水系 · 西南':[(-70,400.5),(-56,404),(-47,430),(-38,453),(-36,469),(-43,490),(-44,515),(-57,535),(-78,544),(-98,538),(-116,514),(-113,477),(-100,443),(-96,416),(-85,405)],
   '门前水系 · 东南':[(51,416),(71,405),(89,420),(82,449),(67,475),(52,492),(43,487),(43.7,457),(42.1,430)]}
  for nm,z,A in specs:
   points=[axis(u,r)for u,r in pools[nm]] if nm in pools else polygon17(A)
   G.lake(nm,points,z,fade=8)
  canal=smoothline(polygon17([(1266.87,1181.71),(1271.24,1194.5),(1271.65,1223.35),(1270.57,1250.39),(1264.57,1273.11),(1253.6,1295.42),(1234.72,1325.01)]),3)
  G.lake('润泽东路 · 朗溪段',list(LineString(canal).buffer(3.422).exterior.coords),-.04,fade=4.6,sharp=True)
  G.lake('莲池 · 沁园廉园',polygon17([(1501.6,964.4),(1513.48,972.96),(1519.8,987.6),(1525.67,999.5),(1535.3,1011.3),(1539.3,1024.9),(1530.6,1029.3),(1516.5,1015.6),(1511.9,1005.3),(1509.7,986.9)]),1.91,'Pond',fade=4.63)
  log('water bodies',len(G.LAKES))


 @staticmethod
 def platforms():
  # sports and walkable plateaux
  for item in manifest:
   o=item;code=o['code']
   if o['group'] in ('future','library','gate') or code=='CUL-01':continue
   x,y=o['x'],o['y'];w=o['width'];d=o['depth'];a=o['angle']
   z=o['z']-.083
   if code in ['S-01','S-02']:
    # leave room for the eastern tribune and short northern bleachers
    delta=5 if code=='S-01' else -3.15
    x,y=at(x,y,a,delta,0);w+=2*abs(delta)+4
   if code=='CUL-03':
    import amphitheatre
    amphitheatre.bowl(x,y,o['z'],a)
    continue
   if code=='CUL-02':w-=8;d-=4
   G.patch(x,y,w+6.2,d+6.2,a,z,9 if o['group']=='dorm' else 12.62)
   G.clear(x,y,w+7.2,d+7.2,a)
   G.flat.append((x,y,w,d,a,z))
   G.morepoints.append(np.asarray(Polygon(rect(x,y,w+4.25,d+4.25,a)).segmentize(5.1).exterior.coords))
  # Re-assert the immediate perimeter after neighbouring grades have been blended
  for x,y,w,d,a,z in G.flat:G.patch(x,y,w+2.67,d+2.67,a,z,3.85)
  # Staggered wings of the eastern offices protrude beyond the rectilinear
  # atlas bounds. The eaves of the arc, stair core and forecourt have their
  # own breaklines. Keep a berm by the north side of the circular terrace.
  for x,y,r,z,f in [(495.62,38.898,24.21,10.137,12.36),(275.77,20.873,4.376,8.74,3.96)]:
   G.disc(x,y,r,z,f);G.protect(ring(r+2.73,n=64,x=x,y=y))
   for rx in [r-.4,r+.97,r+2.48]:
    G.morepoints.append(np.array(ring(rx,n=max(22,round(3.94*rx)),x=x,y=y)))
  G.patch(326.98,56.58,44.238,17.81,0,8.706,3.4)
  G.patch(-46.4,53.6,39.,53.,0,4.74,11)
  G.clear(-46.4,53.6,41,53)
  G.patch(1.28,81.,36.,49.,0,4.47,16)
  G.clear(1.28,80.,38.,50.)
  X,Y,k=G.cell(0,0,106,108)
  r=np.hypot(X,Y);deg=np.degrees(np.arctan2(Y,X))
  rim=5.56-.012*np.maximum(r-44,0)
  # Broad, uninterrupted grass on the main entrance slope
  m=ease((deg+95)/15)*ease((12-deg)/12)
  # Fit the whole downslope to the actual spline, including the two willow clusters.
  S1=np.asarray(G.LAKES[0][1])
  B=np.degrees(np.arctan2(S1[:,1],S1[:,0]));D=np.hypot(*S1.T)
  sel=np.where((B>-69)&(B<-1)&(D<101))[0]
  sel=sel[np.argsort(B[sel])]
  rr=np.interp(deg,B[sel],D[sel],left=96.,right=80.95)
  rr=np.clip(rr,79.,96.)
  val=np.clip((r-54.45)/(rr-54.45),0,1.36)
  grade=5.52*(1.-val)+.48*(val-ease(val))*ease((rr-r)/9)
  grade-=.373*ease((r-rr+1.8)/4.)-.159*ease((r-55)/5)
  hill=(1-m)*rim+m*grade
  t=ease((69-r)/14)
  t=np.maximum(t,ease((rr+5.-r)/5.)*m)
  # Stepped retaining garden on the eastern quadrant, behind the boardwalk
  m2=ease((deg+10)/9)*ease((73-deg)/13)
  t=np.maximum(t,ease((84.5-r)/4.5)*m2)
  hill=hill*(1-m2)+m2*(5.5-np.clip((r-57.)/22.6,0,1)*4.68)
  hill-=ease((Y-22)/21)*ease((-X-24)/11)*.68
  G.grid[k]=G.grid[k]*(1-t)+hill*t
  G.protect(ring(88.,-105,85,48)+ring(55.,85,255,40))
  G.protect(ring(54,0,360,46))
  # Project axis at 45 degrees. r is positive from the library towards the gate.
  for r1,r2,w,z,fade in [(194,270.21,83.28,1.13,5.2),(276,319,72,-.38,7.2),(309,445,60.2,-.405,8.1),(441,512,93,-.4,8.4),(506,535,65,-.63,9.5)]:
   x,y=axis(0,(r1+r2)/2);G.patch(x,y,w,r2-r1,45,z,fade)
   G.clear(x,y,w+1.2,r2-r1+1.83,45)
  G.patch(*axis(0,234.4),82.,74.,45,1.125,3.7)
  G.patch(*axis(0,187.02),29.41,14.2,45,.63,1.86)
  G.clear(*axis(0,185.),36,21.,45)
  # Hide the bed behind the face of the promenade. Its threshold is at r=177.19.
  G.patch(*axis(0,173.01),35,8.31,45,-1.48,2.73)
  # Descending plaza steps need a consistent substrate rather than a grass wedge.
  for n in range(13):
   G.patch(*axis(0,270.41+.58*n),83.72,1.21,45,.841-min(4,n)*.172-max(0,n-7)*.166,.91)
  for j in [-1,1]:
   G.patch(*axis(j*37.94,485),26.55,23,45,-.46,5.4)
  G.patch(*axis(0,286.86),90.,19.,45,-.42,3.2)
  G.patch(*axis(0,394),125.14,13.16,45,-.402,4.2)
  G.patch(*axis(0,453.5),54.7,11.33,45,-.39,3.48)
  # high edges of bridge landing
  G.patch(158.94,11.92,8.5,16,0,1.109,3.2)
  G.patch(77.,-7.3,9.,8,0,1.01,3.2)
  for x,y in [(114.4,13.12),(115.9,-9.42)]:
   G.disc(x,y,2.19,.41,3.49);G.disc(x,y,.65,.78,2.1)
  log('site grades')
 @staticmethod
 def road(name,P,w=7.4,kind='lane',kerb=True,lamps=False,paired=False,mark=None,smooth=True):
  P=np.asarray(P)
  if smooth:pts=smoothline(P,1.67)
  else:
   k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
   pts=np.column_stack([np.interp(np.linspace(0,k[-1],round(k[-1]/1.52)+1),k,coord)for coord in P.T])
  tangent=np.gradient(pts,axis=0)
  normal=tangent[:,::-1]*[-1,1]/np.linalg.norm(tangent,axis=1)[:,None]
  height=G.sample(*pts.T);ds=np.median(np.linalg.norm(np.diff(pts,axis=0),axis=1))
  mat={'avenue':'Road','lane':'Road','street':'Road','path':'Paver','trail':'Concrete','deck':'Deck','hwy':'RoadGrey','ramp':'Paver'}[kind]
  road=LineString(pts).buffer(w/2,cap_style=2)
  if road.geom_type!='Polygon':road=road.convex_hull
  l=len(G.roads)+1
  imgpoly=np.rint(np.asarray(road.exterior.coords)+G.size).astype('i')
  cv2.fillPoly(G.roadmask,[imgpoly],255)
  cv2.polylines(G.mask,[np.rint(pts+G.size).astype('i')],False,255,int(w+3))
  G.roads.append(dict(name=name,p=pts,normal=normal,w=w,h=height,kind=kind,mat=mat,k=kerb,l=lamps,rows=paired,mark=mark or (kind in ('avenue','street','hwy')),shape=road,s=ds))
  # Smooth the roadbed across slopes, keep endpoint heights at intersections.
  smoothheight=gaussian_filter1d(height,4.1 if kind in ['avenue','street','hwy','lane'] else 2.21,mode='nearest')
  for c in [-1,0,1]:G.morepoints.append((pts+normal*(w*.53*c))[::2])
  for (x,y),h in zip(pts[::2],smoothheight[::2]):
   d=w/2;fade=3.8 if w>5 else 2.42
   r=d+fade
   i=round(x)+G.size;j=round(y)+G.size
   if not (r+1<i<2*G.size-r and r+1<j<2*G.size-r):continue
   r=int(np.ceil(r))
   Y,X=np.ogrid[-r:r+1,-r:r+1]
   W=ease((r-np.hypot(X,Y))/fade).astype('f')
   q=G.grid[j-r:j+r+1,i-r:i+r+1]
   q+=W*(h-q)
 @staticmethod
 def terrain_mesh():
  # Irregular triangulation with breaklines sampled along water, roads and plazas.
  rng=np.random.default_rng(121)
  points=[]
  def net(x0,y0,x1,y1,delta,noise=.03,bounds=None):
   t=np.mgrid[x0:x1:delta,y0:y1:delta].reshape(2,-1).T
   if bounds:
    a,b,c,d=bounds
    t=t[(t[:,0]<a)|(t[:,0]>c)|(t[:,1]<b)|(t[:,1]>d)]
   return t+rng.uniform(-noise,noise,t.shape)*delta
  points.append(net(-1190,-1190,1190,1190,11.3,.11,(-585,-676,795,955)))
  points.append(net(-595,-687,802,963,4.5,.12,(-101,-238,231,141)))
  points.append(net(-104,-242,235,144,1.445,.098))
  # very fine entrance bank and stone steps
  for x,y,r in [(0,0,88),(127,-130,33),(341,-344,48)]:
   s=net(x-r,y-r,x+r,y+r,1.05,.09);points.append(s[np.hypot(s[:,0]-x,s[:,1]-y)<r])
  points+=G.morepoints
  # Extract local contours after road grading. The narrow reed belt follows the
  # actual terrain/water intersection, including bays inside the traced shoreline.
  G.waterline=[]
  G.waterheight=np.full_like(G.grid,-100.)
  for li,(nm,poly,water,mt) in enumerate(G.LAKES):
   shape=Polygon(poly);a,b,c,d=shape.bounds
   x0=max(-G.size,math.floor(a)-6);x1=min(G.size,math.ceil(c)+6)
   y0=max(-G.size,math.floor(b)-6);y1=min(G.size,math.ceil(d)+6)
   if x1<=x0 or y1<=y0:
    G.waterline.append([]);continue
   lookup=(slice(y0+G.size,y1+G.size+1),slice(x0+G.size,x1+G.size+1))
   Z=G.grid[lookup]
   local=np.array(poly)-[x0,y0]
   cv2.fillPoly(G.waterheight[lookup],[np.int32(np.rint(local))],float(water))
   Zf=cv2.resize(Z,((Z.shape[1]-1)*3+1,(Z.shape[0]-1)*3+1),interpolation=cv2.INTER_LINEAR)
   wet=np.uint8(Zf<water)
   # Shore contours are kept only where a water polygon exists.
   valid=np.zeros_like(wet,'uint8')
   cv2.fillPoly(valid,[np.rint(3*local).astype('i')],1)
   valid=cv2.dilate(valid,np.ones((5,5),'uint8'))
   paths,_=cv2.findContours(wet,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
   result=[]
   for contour in paths:
    q=contour.reshape(-1,2)[::2]
    q=q[valid[q[:,1],q[:,0]]>0]/3.
    if len(q)<3:continue
    # Refine the integer contour to sub-grid elevation by a Newton step along the slope.
    X=q[:,0]+x0;Y=q[:,1]+y0
    for k in range(2):
     dx=(G.sample(X+.19,Y)-G.sample(X-.19,Y))/.38;dy=(G.sample(X,Y+.19)-G.sample(X,Y-.19))/.38
     fac=(water-G.sample(X,Y))/(dx*dx+dy*dy+.0001)
     X=X+np.clip(dx*fac,-.62,.62);Y=Y+np.clip(dy*fac,-.62,.62)
    pos=np.column_stack((X,Y))
    if len(pos)>2:
     points.append(pos);result.extend(pos.tolist())
     mag=np.sqrt(dx*dx+dy*dy+.00001)
     points.extend([pos+.64*np.column_stack((dx/mag,dy/mag)),pos-.64*np.column_stack((dx/mag,dy/mag))])
   G.waterline.append(result)
  log('waterline samples',sum(map(len,G.waterline)))
  points.append(np.array(Polygon(rect(0,0,2400,2400)).segmentize(12.).exterior.coords))
  xy=np.concatenate(points)
  xy=xy[np.max(abs(xy),axis=1)<=1200]
  xy=np.unique(np.rint(xy*10).astype('i'),axis=0)*.1
  faces=Delaunay(xy).simplices.astype('i',copy=True)
  zv=G.sample(*xy.T)
  ctr=xy[faces].mean(axis=1)
  I=np.rint(ctr+G.size).astype('i')
  typ=np.zeros(len(faces),'uint8')
  typ[G.campus[I[:,1],I[:,0]]==0]=2
  typ[(np.hypot(*ctr.T)<96) | ((abs(ctr[:,0]-138)<62)&(abs(ctr[:,1]+112)<52))]=1
  typ[(G.wmask[I[:,1],I[:,0]]!=0)&(zv[faces].mean(axis=1)<G.waterheight[I[:,1],I[:,0]]+.16)]=3
  # Edge positions of every segment re-use the same sampled height field
  emit('浦口校区 · 整地地表','site',(0,0,0,0),np.c_[xy,zv],np.full(len(faces),3),faces,typ,['Clover','Grass','Backdrop','Shore'],smooth=True)
  np.savez_compressed(ROOT/'Source'/'ground.npz',xy=xy.astype('f'),z=zv.astype('f'),f=faces)
  log('TIN',len(xy),len(faces))
  G.morepoints.clear()
  # Surrounding hills are in the original DEM, with a matched collar at the seam
  x=np.unique(np.r_[np.arange(-8050,-1200,33),np.arange(-1200,1200.1,12),np.arange(1200,8040,33)])
  X,Y=np.meshgrid(x,x)
  z=dem(X,Y)
  z-=4*ease((2050-np.maximum(abs(X),abs(Y)))/850)
  t=ease((1232-np.maximum(abs(X),abs(Y)))/32)
  near=G.sample(X,Y)
  z+=t*(near-z)
  G.extentgrid=x;G.extentheight=z
  u=np.arange(len(x)**2).reshape(X.shape)[:-1,:-1].ravel()
  f=np.column_stack([u,u+1,u+1+len(x),u+len(x)])
  inds=np.max(abs(np.c_[X.ravel()[f[:,0]],Y.ravel()[f[:,0]],X.ravel()[f[:,2]],Y.ravel()[f[:,2]]]),axis=1)
  f=f[inds>1200]
  emit('老山及浦口远景 · COP GLO-30','back',(0,0,0,0),np.c_[X.ravel(),Y.ravel(),z.ravel()],np.full(len(f),4),f,np.zeros(len(f)),['Backdrop'],smooth=True)
  log('backdrop',len(f))

