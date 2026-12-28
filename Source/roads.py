"""Campus carriageways, walks, trees, lamps and kerb breaks at junctions."""
from terrain import *
rand=random.Random(3311)
def align():
 def route(n,P,w=7.3,k='lane',l=True,b=True,c=True,s=True):
  G.road(n,polygon17(P),w,k,c,l,b,smooth=s)
 def path(n,P,w=3.6,l=False,s=True):
  route(n,P,w,'path',l,False,False,s)
 route('雨山西路 · 东段',[(2039,1001),(1904,1066),(1798,1173),(1746,1202),(1580,1303),(1538,1338),(1511,1390),(1474,1480),(1441,1557),(1394,1653),(1373,1714)],23.2,'hwy')
 route('雨山西路 · 南段',[(1339,1762),(1264,1814),(1130,1895),(951,2005),(805,2090),(582,2222)],25.7,'hwy')
 route('校外东环岛',ring(34,0,360,39,1368,1746),16.5,'hwy',True,False)
 route('狮山路',[(118,616),(283,449),(436,345),(580,287),(711,263),(855,250),(1053,209),(1284,131),(1452,44),(1570,7)],20.8,'hwy')
 route('八里路',[(640,24),(741,162),(845,278),(925,394),(1028,546),(1108,641),(1231,692),(1384,728),(1482,744),(1584,744),(1720,724),(1887,659)],15.3,'hwy')
 route('大马山路',[(1330,90),(1429,331),(1530,593),(1584,744),(1656,889),(1709,1015),(1798,1173)],15.4,'hwy')
 route('光明路',[(159,635),(279,719),(336,848),(388,1031),(428,1168),(490,1322),(619,1645),(730,1918),(790,2061)],22.6,'hwy')
 route('校外道路 · 南侧',[(685,1817),(812,1810),(998,1794),(1150,1781),(1289,1763),(1335,1748)],11.6,'street')
 # divide the southeast axis and keep the ends free for the gate island
 for q,name in [(-1,'进校方向'),(1,'出校方向')]:
  G.road(name,[axis(q*u,r) for u,r in [(17.8,285),(17.96,335),(18.2,372),(18.33,429),(18,462),(17.93,488),(17,508),(16,525)]],10.84,'avenue',True,True,False)
 G.road('校门 · 外侧入口',[axis(-15.2,514),axis(-12,540),axis(5,578),pos(1446,1550)],13.6,'street',True,True)
 G.road('校门 · 外侧出口',[axis(15.6,511),axis(20,526),axis(31,535),pos(1459,1510)],10.7,'street',True,True)
 for r,half in [(286,46.2),(394,61.5),(453,23.33)]:G.road('中轴横路 '+str(r),[axis(-half,r),axis(half,r)],9.21,'street',True,False)
 route('润泽东路',[(1256.45,1343.05),(1261.74,1337.34),(1268.76,1326.61),(1277,1300),(1280,1265),(1279,1221),(1284,1162),(1277,1102),(1262,1062),(1239,1022),(1195,979),(1133,955),(1079,935)],8.2,'avenue')
 route('润泽西路',[(1193.2,1406.43),(1186.4,1409.39),(1173,1401),(1140,1405),(1098,1407),(1039,1402),(976,1397),(932,1383),(898,1360),(874,1323),(866,1278),(842,1236),(812,1217)],8.4,'avenue')
 route('竞慧路',[(1282,1164),(1267,1120),(1248,1080),(1191,1062),(1111,1063),(1028,1062),(944,1056)],8.34,'lane')
 route('文心路',[(1079,935),(1065,912),(1052,878),(1026,842),(1011,779),(990,720),(945,678),(913,635),(890,594),(872,559),(851,500),(814,421),(803,353),(790,289)],7.62,'street')
 route('文济路',[(1082,936),(1049,965),(1019,983),(955,995),(925,1003),(933,1058),(941,1119),(894,1141),(861,1174),(812,1217)],7.18,'street')
 route('泽园路',[(812,1217),(785,1215),(756,1191),(737,1150),(722,1094),(702,1038),(682,982),(649,910),(623,850),(599,804),(587,754),(595,700),(624,642),(699,593),(785,582),(846,581),(881,579)],7.5,'street')
 route('澄园路',[(754,1191),(721,1191),(675,1180),(643,1167),(594,1143),(536,1123),(496,1157),(480,1212),(478,1265),(513,1344),(570,1450),(598,1521),(634,1597),(667,1666),(709,1720),(743,1757),(771,1785),(824,1785),(909,1788),(1018,1783),(1098,1777),(1175,1766),(1213,1750),(1208,1671),(1214,1580),(1184,1544)],7.15,'lane')
 route('学院路',[(1186,1543),(1142,1554),(1106,1565),(1064,1570),(1025,1573),(980,1576),(972,1591),(953,1596.1),(917,1598.2),(884,1604.2),(840,1618.4),(813,1625.3),(778,1595.5),(726,1559),(685,1532),(651,1520),(598,1521)],6.8,'street')
 route('沁园路',[(1343.5,1407.5),(1356.2,1392.1),(1360,1355),(1352.25,1306),(1352,1241),(1353,1208),(1352,1188),(1307,1189),(1285,1182)],7.18,'street')
 route('东区山道',[(1352,1205),(1381,1202),(1434,1201),(1492,1187),(1537,1166),(1601,1127),(1672,1098),(1726,1082)],7.12,'street')
 route('行政北路',[(1283,1104),(1305,1059),(1306,1004),(1297,975),(1272,964),(1232,981),(1194,979)],6.82,'lane')
 route('沁园北路',[(1283,1124),(1314,1109),(1346,1108.39),(1369,1107.72),(1384,1106.24),(1388,1046),(1386,979),(1420,952),(1469,941),(1523,910),(1616,849)],6.14)
 route('沁园东路',[(1387,1100),(1436,1111),(1486,1100),(1491,1055),(1492,992),(1483,947),(1523,910)],6.37)
 route('沁园里街',[(1588,1135),(1583,1119),(1564,1103),(1524,1080),(1506,1050),(1491,1032)],5.86)
 route('润园东路',[(1081,935),(1102,924),(1135,926),(1144,946),(1186,960),(1194,979)],5.65,'lane',True,False)
 route('润园北街',[(1011,767),(1043,780),(1106,785),(1137,765),(1128,723),(1079,709),(1023,711),(990,720)],5.20,'lane',True,False)
 route('泽园南街',[(674,966),(638,953),(576,925),(554,972),(578,1003),(637,1029)],3.28,'path',False,False,False)
 # East access to the stadium and the three recent dormitories
 path('体育场东侧',[(1273,754),(1276,800),(1277,850),(1269,863)],3.4,True)
 path('新公寓连接路',[(1270,900),(1324,897),(1362,902),(1409,904)],4.2,True)
 path('公寓西南路',[(1270,901),(1264,923),(1261,946),(1276,966)],3.2)
 path('润园看台通道',[(1137,766),(1208,752),(1263,763)],4.58)
 path('体育场西侧',[(1137,769),(1146,801),(1147,857),(1147,919),(1172,950)],4.4,True)
 # Academic precinct and the two east-west cuts across the main road
 path('敏达楼前',[(862,1254),(910,1253),(951,1249),(956,1259),(958,1299),(967,1311),(1015,1312),(1022,1358),(1025,1403)],6.8,True)
 path('敏行南路',[(901,1363),(956,1376),(985,1378),(1025,1379)],4.83)
 path('敏知楼前',[(1018,1327),(1048,1334),(1111,1336),(1160,1341)],6.4,True)
 path('敏知东侧',[(1113,1324),(1111,1359),(1115,1407)],5.42)
 path('报告厅外路',[(848,1243),(866,1221),(885,1208),(923,1213),(952,1248)],4.4,True)
 path('敏达北侧',[(867,1274),(875,1256),(882,1238)],3.9)
 path('得一前路',[(1024,1316),(1024,1278),(1030,1257),(1041,1241),(1049,1225),(1056,1205)],7.5,True)
 path('坡南支路',[(954,1262),(984,1263),(1029,1264)],3.5)
 path('得一西路',[(942,1119),(951,1150),(964,1179),(975,1206),(999,1225),(1027,1228)],3.3)
 path('图书馆后路',[(1004,1062),(1002,1092),(1003,1118),(1007,1127)],6.14)
 path('图书馆停车区',[(1033,1062),(1036,1090),(1032,1118)],6.73)
 path('栈桥东侧步道',[(1177,1074),(1176,1100),(1179,1133),(1181,1173),(1185,1228),(1186,1274),(1172,1296)],5.73,True)
 path('竞秀南侧',[(1185.2,1252.14),(1216,1252),(1245,1251.9),(1262.3,1251.11)],4.08)
 path('竞秀东侧',[(1253.1,1081),(1256.21,1114),(1257.67,1144.36),(1261.83,1175.51),(1263.48,1221),(1262.1,1250),(1254.1,1273.2),(1233.4,1304.8),(1219.1,1320.57)],3.479)
 path('竞慧中庭',[(1111,1063),(1110,1040),(1104.6,1032),(1105.3,1024),(1110.3,1017)],4.06)
 path('竞慧中庭东侧',[(1110,1040),(1116.19,1032),(1116.56,1023),(1110.3,1017)],3.81)
 path('竞慧中庭后路',[(1112,996),(1120,954)],4.52)
 path('竞慧北路',[(1011,986),(1073,990),(1125,991),(1180,987),(1199,980)],4.82)
 path('文心门前',[(955,997),(992,978),(1042,959),(1040,897),(1024,867),(1004,862),(981,863),(960,863)],4.1)
 path('文济门前',[(1025,828),(1014,804),(963,798),(951,787)],4.0)
 path('研修中心中轴北',[(1024,1402),(1025,1456)],7.65,True)
 path('研修中心中轴',[(1028,1560),(1026,1582),(1023,1625)],7.65,True)
 path('研修中心中轴南',[(1025,1722),(1025,1788)],7.65,True)
 path('研修中心南北步道',[(970,1587),(966.95,1643),(961.32,1664),(959,1703),(968,1779)],4.52)
 path('体育馆前',[(1090,1569),(1091,1629),(1090,1708),(1090,1778)],6.1,True)
 path('体育馆门前',[(1090,1590),(1112,1584),(1207,1584)],5.8)
 path('研修区支路',[(802,1599),(805,1667),(804,1729),(804,1782)],5.72,True)
 for j,y in enumerate([1604,1666,1729]):
  path('南区 · 横街 '+str(j+1),[(801,y),(887,y),(963,y)],4.7)
 # Links across the axis
 for j,P in enumerate([[(1184,1544),(1214,1534),(1234.44,1516.81),(1258.61,1491.91)],[(1349.44,1401.09),(1362,1414),(1371,1418),(1384,1410)],[(1186.21,1409.5),(1175,1419),(1167,1445),(1168,1483),(1184,1544)],[(1252.26,1363.18),(1287.3,1398.7),(1318.5,1431.97)]]):
  if j==0:route('南门支路1',P,7.71)
  elif j==1:path('东侧桥头林径',[(1343.5,1407.5),(1361.34,1407.35),(1378.2,1400.24),(1386.5,1392.64)],2.71)
  elif j==3:path('东北池 · 草坡小径',P,2.54)
  else:route('南门支路3',P,6.572)
 path('藏龙山 · 西麓',[(1354,1251),(1376,1256),(1391,1268),(1418,1270)],3.2)
 path('书局 · 林径',[(1391,1268),(1397,1252),(1407,1230),(1427,1220),(1434,1203)],2.64)
 path('书局 · 南面沿湖',[(1417,1270),(1445,1269),(1458,1255),(1459,1233),(1459,1194)],3.27)
 path('东区坡路',[(1459,1234),(1492,1263),(1508,1284),(1519,1279),(1554,1254),(1587,1233),(1584,1194),(1580,1140)],4.43)
 path('金培中心前路',[(1386,979),(1415,953),(1448,942),(1478,934),(1495,903)],4.29)
 path('沁园 · 楼前步道',[(1574,1184),(1587,1170),(1591,1136),(1612,1113),(1644,1092),(1697,1064)],3.29)
 path('沁园 · 东一路',[(1485,946),(1511,936),(1544,925),(1560,916)],4.07)
 path('沁园 · 东二路',[(1520,933),(1545,947),(1578,988),(1600,1004),(1630,1059),(1643,1090)],3.51)
 path('沁园 · 西侧小路',[(1490,1033),(1514,1044),(1559,1017),(1575,1004),(1617,980),(1658,958)],2.7)
 path('沁园 · 莲池西径',[(1491,985),(1503,991),(1506,1013),(1514,1044)],2.03)
 path('中和 · 东侧',[(1386,1100),(1392,1137),(1385,1164),(1328,1168),(1288,1177)],4.43)
 path('中和 · 车道',[(1391,1135),(1419,1134),(1449,1123),(1482,1096)],4.271)
 path('东区连廊',[(1282,1207),(1353,1205)],10.3)
 path('书院便道',[(648,1150),(639,1143),(586,1124),(548,1132)],3.31)
 path('钟塔林径',[(596,709),(622,700),(669,674),(705,663),(733,683),(755,718),(780,736),(798,729)],4.12,True)
 path('钟塔东林径',[(798.1,729.03),(817.24,716.45),(833.48,710.14),(849.36,712.19),(868.32,723.4),(888.21,741.84),(899.6,749.68),(917.48,748.45),(931.1,751.34),(947,769.86),(953.8,781.14),(960,790.04)],3.32)
 path('林间步道',[(713,598),(642,565),(597,551),(540,516),(532,446),(564,403),(571,353),(617,304),(636,282),(640.1,273.2)],2.37)
 path('泽园阶梯道',[(812,1216),(833,1192),(870,1143),(861,1083),(829.68,1026),(801,972),(803,913),(799,890),(775,854),(742,842),(719,762),(672,713),(680,667)],3.41,True)
 path('澄园小径',[(566,1130),(611,1184),(602,1250),(570,1314),(575,1356),(590,1419),(600,1517)],3.87,True)
 path('西南山路',[(841,1240),(811,1319),(830,1385),(875,1453),(942,1491),(990,1516)],3.21)
 path('山顶小径',[(813,1218),(762,1269),(721,1360),(736,1432),(714,1482),(701,1511),(694,1537)],2.4)
 # Short perpendicular access alleys between rows
 for o in manifest:
  code=o['code']
  if code[:3] in ['D-R','D-Z','D-C','D-Q'] and code!='D-ZG':
   wid=o['width'];d=o['depth'];e=d/2+3.53
   X,Y=o['x'],o['y']
   pts=[at(X,Y,o['angle'],s*(wid/2+(.13 if code[:3] in ['D-Z','D-C'] else 4.32)),-e)for s in (-1,1)]
   if code[:3]=='D-R':
    r0=next(j for j in G.roads if j['name']=='文心路')
    p=r0['p'][np.argmin(abs(r0['p'][:,1]-pts[0][1]))]
    if p[0]<pts[0][0]:pts[0]=p
   if code=='D-Z13':
    pts[0]=at(X,Y,o['angle'],-wid*.5+8.93,-e)
   if code in ('D-R03','D-R05','D-R07'):
    u,v={'D-R03':(919.16,482.34),'D-R05':(956.98,555.18),'D-R07':(1007.7,628.08)}[code]
    pts=[pts[0],pos(u-8.5,v),pos(u+8.5,v),pts[1]]
   G.road('楼前步道 · '+code,pts,2.77,'path',False,False)
 path('润园驿站南侧',[(807.04,371.38),(822.427,363.346),(827.2,357.62),(827.181,352.746)],3.42)
 path('润园驿站北街',[(797.431,323.162),(809.491,322.677),(826.128,322.621),(834.511,322.741)],3.051)
 path('润园驿站西侧',[(827.981,322.611),(826.979,331.9),(826.998,341.976),(827.122,344.657)],3.56,False)
 # Uniform engineered pavement below the two surveyed stair flights.
 G.patch(*axis(0,286.54),95.7,21.31,45,-.405,3.82)
 G.patch(*axis(0,299.7),50.5,17.84,45,-.405,4.24)
 G.clear(*axis(0,285.54),86.5,22.11,45)
 log('road alignments',len(G.roads))


def strip(m,A,B,mat):
 # A is the rightmost edge looking along the path
 i=len(m.v)
 m.v.extend(np.stack([A,B],axis=1).reshape(-1,3).tolist())
 for j in range(len(A)-1):
  v=i+2*j;m.idx(mat,v,v+2,v+3,v+1)
def dress():
 import parking
 idx=shapely.STRtree([d['shape'] for d in G.roads])
 # sign/pole mask excludes the actual buildings rather than a bounding rectangle of the campus
 block=G.PARK.copy()
 for o in manifest:
  if o['group']!='future':G.paint(block,rect(o['x'],o['y'],o['width']+.68,o['depth']+.68,o['angle']))
 # Forecourt asphalt and door recesses are kept clear at the east and south canteens.
 for u,v,w,d,a in [(1023,1637.,61.5,55.,0),(1026,1557.,32.,25.,0),(1379.,1072.6,21.,41.,1.6),(691.5,1175.1,51.,19.21,0),(1016.3,730.,15.,19.1,0),(1035.,711.8,23.,13.,0),(975.,753.1,42.4,15.4,26.22),(1015.39,731.704,42.6,17.9,26.22)]:
  G.paint(block,rect(*pos(u,v),w,d,a))
 def freepoint(x,y):
  i=round(x)+G.size;j=round(y)+G.size
  if max(i,j)>=G.size*2 or min(i,j)<0:return False
  return not (G.roadmask[j,i] or G.wmask[j,i] or block[j,i])
 # Use different sub-millimetre offsets at crossings
 for index,road in enumerate(G.roads):
  name=road['name'];pts=road['p'];N=road['normal'];W=road['w'];w=W/2
  kind=road['kind'];outside=kind=='hwy';curb=road['k'];lamps=road['l']
  heavy=kind in ('hwy','avenue','street','lane')
  code='back/外围交通' if outside else ('site/车行路网' if heavy else 'site/慢行系统')
  h=(.094 if heavy else .067)+(index%9)*.0014
  road['dh']=h
  def ribbon(dx,dh=0):
   xy=pts+N*dx
   return np.c_[xy,G.sample(*xy.T)+h+dh]
  if name=='栈桥东侧步道':road['mat']='Road'
  test=np.stack([pts,pts+N*w,pts-N*w],axis=0)
  hits=np.zeros((3,len(pts)),bool)
  a,b=idx.query(shapely.points(test.reshape(-1,2)),predicate='dwithin',distance=.71)
  hits.reshape(-1)[a[b!=index]]=True
  with Mesh(f'{index+1:03d} · '+name,code) as m:
   count=max(2,math.ceil(W/2.43))
   axial=name in ['进校方向','出校方向']
   if name=='中轴横路 286':continue
   if axial:
    # First end is built in parvis.py using rounded stone curbs and worn markings.
    hits[:,:10]=True
   strips=[ribbon(o) for o in evenly(-w,w,count)]
   if axial:
    for striprow in strips:
     striprow[10,:2]-=np.array(rot(0.,.406,45.))
     striprow[10,2]=-.3031
   for A,B in zip(strips,strips[1:]):
    strip(m,A[10:] if axial else A,B[10:] if axial else B,road['mat'])
   # Close the edges down to subsurface. End caps at joins are buried in the
   # adjacent surface, except on the designed curb cuts and ramp entrances.
   if not outside:
    for row in [strips[0][10:] if axial else strips[0],strips[-1][10:][::-1] if axial else strips[-1][::-1]]:
     low=row.copy();low[:,2]-=.315
     strip(m,low,row,'StoneBorder' if heavy else 'Concrete')
    for j in ([len(pts)-1] if axial else [0,len(pts)-1]):
     row=np.array([k[j] for k in strips][::(1 if j else -1)])
     low=row.copy();low[:,2]-=.327
     strip(m,low,row,'StoneBorder' if heavy else 'Concrete')
   # Interpolate the actual road mesh instead of resampling terrain at a
   # large positive distance. This keeps paint on the road, even over bumps.
   def paint(dx):
    ix=(dx+w)/W*count; k=min(count-1,int(ix))
    ar=strips[k]+(strips[k+1]-strips[k])*(ix-k)
    ar[:,2]+=.0021
    return ar
   for s1,s in enumerate([1,-1]):
    b=s1+1
    if curb:
     # Drive aprons interrupt the curb and outer paver verge.
     edge0=np.rint(pts+s*N*(w+.42)+G.size).astype('i')
     e=np.clip(edge0,0,2*G.size)
     sel=G.PARK[e[:,1],e[:,0]]!=0
     hits[b,sel]=True
     # Inner curb and seam. Break at crossings.
     A=ribbon(s*(w-.17),.12);B=ribbon(s*(w+.16),.12)
     bot=A.copy();bot[:,2]-=.27
     bot2=B.copy();bot2[:,2]-=.38
     C=ribbon(s*(w+1.58),.102);D=C.copy();D[:,2]-=.41
     L=paint(s*(w-.53));R=paint(s*(w-.40))
     for j in range(len(pts)-1):
      if hits[b,j] or hits[b,j+1]:continue
      def q(mat,aa,bb):
       if s>0:m.face(mat,aa[j],aa[j+1],bb[j+1],bb[j])
       else:m.face(mat,bb[j],bb[j+1],aa[j+1],aa[j])
      q('Edge' if j%5 else 'StoneBorder',A,B)
      q('StoneBorder',bot,A);q('StoneBorder',B,bot2)
      if not outside and W>6.9:q('Paver',B,C);q('StoneBorder',C,D)
      if road['mark']:q('Marking',L,R)
   if road['mark']:
    for x in ([0] if not outside else [-5.26,-.19,.19,5.26]):
     A=paint(x-.064);B=paint(x+.064)
     for j in range(len(pts)-1):
      if (not (outside and abs(x)<1) and (j%5>1)) or hits[0,j] or hits[0,j+1]:continue
      m.face('LineYellow' if outside and abs(x)<1 else 'Marking',A[j],A[j+1],B[j+1],B[j])
   # Dark drain gratings and stop lines
   if heavy and not outside:
    for j in range(7,len(pts)-1,19):
     v=1 if j%2 else -1;p=pts[j]+N[j]*(w-.68)*v
     if hits[0,j]:continue
     angle=degrees(atan2(-N[j,0],N[j,1]))
     ht=G.sample(*p)+h+.023
     m.tile(*p,ht,.84,.46,'Zinc',angle)
     for x in evenly(-.32,.32,7):m.tile(*at(*p,angle,x,0),ht+.006,.042,.36,'Black',angle)
   if kind=='avenue' and len(pts)>28:
    for j in [7,len(pts)-9]:
     angle=degrees(atan2(-N[j,0],N[j,1]))
     if hits[0,j]:continue
     for a in np.arange(-w+.99,w-.94,.81):
      A,B=paint(a-.19),paint(a+.19)
      l=min(1,1.38/road['s'])
      for u,v in [(j-1,j),(j,j+1)]:
       m.face('Marking',A[j]+(A[u]-A[j])*l,A[j]+(A[v]-A[j])*l,B[j]+(B[v]-B[j])*l,B[j]+(B[u]-B[j])*l)
  if name in ('竞慧路','图书馆后路','栈桥东侧步道'):continue
  if not lamps and not road['rows']:continue
  step=max(2,round((30.8 if heavy else 19.2)/road['s']))
  if lamps:
   for j in range(max(2,round(step*.4)),len(pts)-2,step):
    v=1 if (j//step)%2 else -1
    for s in ([1,-1] if outside else [v]):
     x,y=pts[j]+s*N[j]*(w+(.96 if heavy else .63))
     if axial and j<16:continue
     if not freepoint(x,y):continue
     ang=degrees(atan2(-s*N[j,1],-s*N[j,0]))
     z=G.sample(x,y)+.022
     instance('streetpole' if heavy else 'pathpole',x,y,z,1.22 if outside else 1.,ang,'back/外围交通' if outside else 'street/路灯')
     if outside:
      lx,ly=at(x,y,ang,1.613,0)
      kelvin=(1.,.614,.293) if index%3 else (1.,.834,.599)
      lamp('城道路灯',lx,ly,z+8.957,487.+52*cos(x*.15),kelvin,.37,(.47*cos(radians(ang)),.47*sin(radians(ang)),-1),1.08)
     else:
      lx,ly=at(x,y,ang,1.29 if heavy else .21,0)
      lumens=(585 if heavy else 128)*(1+.078*sin(y*.13))
      lamp('路灯',lx,ly,z+(7.29 if heavy else 3.46),lumens,(1,.742,.48),.27,(.326*cos(radians(ang)),.326*sin(radians(ang)),-1),.83)
  if road['rows']:
   for s in (-1,1):
    for j in range(4,len(pts)-2,max(2,round((12 if outside else 8.69)/road['s']))):
     if hits[1 if s>0 else 2,j]:continue
     x,y=pts[j]+N[j]*s*(w+(3.05 if heavy else 1.42)+rand.uniform(-.24,.51))
     if not freepoint(x,y):continue
     # Deliberately open the view down the ceremonial walk
     lat,long=rot(x,y,-45);lat-=3.25;long=-long
     if 172<long<514 and abs(lat)<33:continue
     G.rt.append((x,y,G.sample(x,y),index,rand.uniform(8.17,11.94) if not outside else rand.uniform(6,10)))
  if (kind in ['lane','street','avenue','hwy'] and len(pts)>12):
   for j in range(rand.randint(6,19),len(pts)-5,rand.randint(42,82)):
    if hits[0,j]:continue
    if not outside and rand.random()<.6:continue
    s=rand.choice([-1,1]);x,y=pts[j]+s*N[j]*w*.42
    lat,long=rot(x,y,-45)
    if abs(lat)<42 and -long<543:continue
    a=degrees(atan2(-N[j,0],N[j,1]))+(180 if s>0 else 0)
    sc=rand.uniform(.95,1.05)
    parking.roadside('car'+str(rand.randrange(5)),x,y,h,a,sc,'back/外围交通' if outside else 'street/车辆')
 log('road details',len(G.rt),'tree stations')

