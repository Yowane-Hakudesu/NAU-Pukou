"""College thresholds and furnishings. The small signs are artistic waypoints."""
from architecture import *
from terrain import G
Z0=(741.05,1005.29)
Z=15.11
AZ=-72.
def grade():
 G.patch(*pos(*Z0),23.18,24.78,AZ,14.937,3.94)
 G.patch(*pos(729.43,1007.16),29.149,14.366,AZ,14.916,5.793)
 G.clear(*pos(*Z0),32.261,37.96,AZ)
 G.clear(*pos(728.74,1005.81),25.35,26.88,AZ)
 G.clear(*pos(1554.1,976.21),14.9,15.)
 G.clear(*pos(730.,1695.),26.,10.12,-47)
 G.clear(*pos(1044.,701.14),34.,13.21,0)
def furniture(m,x,y,z,a):
 m.pillar(x,y,z,.368,.054,'Bronze',17,.331)
 m.pillar(x,y,z,.096,.691,'Steel',11)
 m.pillar(x,y,z+.681,.637,.061,'GymBlack',32)
 m.pillar(x,y,z+.742,.593,.011,'GlassDark',32)
 for k in [-105,9,120]:
  tx,ty=pol(r=.879,a=k+a,x=x,y=y)
  for q in (-1,1):
   for s in (-1,1):
    p=at(tx,ty,k+a,q*.159,s*.192)
    m.rod((*p,z),(*p,z+.427),.017,'Bronze',6)
  m.box(tx,ty,z+.361,.412,.419,.068,'Coffee',k+a)
  for j in range(11):
   theta=k+a-62+12.4*j
   p=pol(.246,theta,tx,ty)
   m.box(*p,z+.423,.023,.047,.367,'Coffee',theta)
  for t in (0,.22,.379):m.arc(tx,ty,z+.417+t,.22,.259,k+a-62,k+a+62,.021,'Bronze',13)
def ze():
 with site('D-ZG','泽园书院 · 玻璃入口','dorm',*Z0,Z,11.21,7.195,6.264,AZ,1,'C','立面按校方泽园书院照片重建。落位参考相邻院落的端部连廊，未经现场复测。','dorm/泽园') as m:
  m.box(.012,-3.391,-.831,15.57,16.986,.769,'Paver')
  m.box(.23,-.932,-.43,10.78,6.31,1.567,'StoneBorder')
  m.box(.22,-.936,1.123,10.789,6.29,.056,'MusicStone')
  m.box(0.,1.39,.0,11.33,4.52,5.462,'Council')
  blocker(m.code,.0,1.127,-.05,11.31,4.21,5.591,parent=m.frame)
  for i in range(9):
   x=.119+i*.191
   m.box(x,-4.149-i*.334,-.532,10.223-i*.317,.387,1.704-i*.139,'StoneBorder')
   m.box(x,-4.153-i*.334,1.132-i*.139,10.237-i*.317,.391,.046,'MusicStone')
   m.box(5.079,-1.172-i*.332,-.514,.411,6.299-i*.034,1.665-i*.139,'MusicStone')
  for k in range(8):
   m.box(5.431+.343*k,-1.231,-.677,.367,5.707,1.711-.151*k,'StoneBorder')
   m.box(5.435+.343*k,-1.231,1.041-.151*k,.372,5.718,.067,'MusicStone')
  # Architectural marker at left, full height lettering.
  m.box(-5.325,-2.466,-.375,.381,10.518,6.457,'ZeBuff')
  m.box(-5.306,-2.471,6.039,.456,10.519,.393,'ZeSlate')
  m.box(-5.303,-2.47,6.421,.526,10.625,.089,'Zinc')
  label('泽园书院',-5.079,-6.194,3.693,1.058,'Ink',90,vertical=True,parent=m.frame,script=True,group='dorm')
  m.box(1.268,1.538,1.188,13.757,.391,4.119,'ZeBuff')
  m.box(1.189,1.437,5.803,14.062,.461,.492,'ZeSlate')
  m.box(7.629,1.555,-.09,.847,.54,6.23,'ZeBuff')
  for x in [3.454,6.939]:m.box(x,1.422,4.76,.188,.442,1.203,'ZeBuff')
  for k in range(6):m.box(4.197,1.478,5.299+k*.091,6.918,.091,.034,'Alu')
  for j in range(13):m.box(7.035,1.338,1.313+j*.316,.511,.091,.024,'Alu')
  m.box(-1.731,-1.796,1.154,5.921,2.68,3.255,'RoomGrey')
  m.box(-1.682,-1.824,4.397,6.202,2.882,.419,'Zinc')
  m.box(-1.765,-1.534,4.81,6.133,2.773,.093,'Nickel')
  for a,x,y,W in [(0,-1.747,-3.169,5.96),(90,1.241,-1.776,2.771),(-90,-4.771,-1.746,2.81)]:
   n=6 if not a else 3
   for i in range(n):
    X,Y=at(x,y,a,(i-(n-1)/2)*W/n,0)
    plate(m,X,Y,1.204,W/n-.012,3.175,'RoomBlue' if i%3==1 else 'RoomGrey',a)
   for u in evenly(-W*.5,W*.5,n):m.box(*at(x,y,a,u,-.04),1.172,.075,.139,3.25,'Alu',a)
   for z in (1.231,2.188,3.571,4.317):m.box(*at(x,y,a,0,-.044),z,W+.114,.106,.079,'Steel',a)
  for s in [-1,1]:
   m.box(-1.715+s*.13,-3.261,1.942,.035,.091,.778,'Silver')
   m.box(-1.747+s*.756,-3.256,2.11,.903,.067,.112,'ParcelBlue')
  m.rod((-1.733,-3.262,3.791),(-1.733,-3.35,3.791),.292,'RockWhite',24,caps=True)
  m.rod((-1.733,-3.353,3.791),(-1.733,-3.376,3.791),.254,'Banner2',24,caps=True)
  m.line([(-1.877,-3.382,3.721),(-1.732,-3.382,3.943),(-1.581,-3.382,3.721)],.03,.029,'RockWhite')
  blocker(m.code,-1.74,-1.96,.009,5.939,2.584,4.097,parent=m.frame)
  blocker(m.code,-5.357,-3.442,.0,.412,9.075,6.171,parent=m.frame)
  m.box(-10.141,-4.32,-.496,8.765,10.32,.454,'Grass')
  m.box(-8.913,-9.774,-.241,7.373,.707,.192,'MossPaver')
  for x in (-8.724,-11.224):
   instance('topiary',x,-3.221,-.097,(1.02,.944,.781),parent=m.frame,group='plants/泽园')
   instance('shrubC',x,-6.437,-.181,1.382,parent=m.frame,group='plants/泽园')
  for j in range(29):
   x=-15.13+j*.331
   m.box(x,.217,-.103,.094,.062,.968,'Snow')
  m.box(-10.441,.223,.47,9.525,.084,.068,'Snow')
  for s in [-1,1]:
   furniture(m,5.967*s,-9.373,-.041,61.*s)
   x=7.661*s
   m.pillar(x,-8.526,-.09,.141,.192,'Granite',12)
   m.pillar(x,-8.526,.06,.044,2.76,'Bronze',9)
   for j in range(12):
    p=pol(.117,30*j,x,-8.526);q=pol(.302,30*j+10.,x,-8.526)
    m.rod((*q,1.09),(*p,2.852),.055,'Banner8',6,.036)
   m.pillar(x,-8.526,1.113,.304,1.771,'Banner8',12,.096)
   m.pillar(x,-8.526,1.461,.285,.097,'GymBlack',11)
  m.box(0,-13.83,-.711,22.66,5.421,.621,'Paver')
  lamp('泽园书院 · 玻璃门',-1.786,-3.711,4.219,87,(1.,.818,.619),.48,parent=m.frame)
def qin():
 f=(*pos(1553.412,979.47),3.252,32.)
 with Mesh('沁园 · 圆门与绿色院牌','dorm/沁园',f) as m:
  m.box(0,0,-.727,8.878,4.32,.849,'Paver')
  m.box(.762,.189,.114,4.879,.37,3.782,'FernGreen')
  m.box(.847,.327,3.882,5.352,.572,.166,'Steel')
  m.box(.817,.052,.119,5.312,.761,.337,'Council')
  # Open round gate, axis horizontal. Small setback to keep the reveal inside the stone ring.
  for j in range(56):
   t0=2*pi*j/56;t1=2*pi*(j+1)/56
   p=lambda a,r,y:(-3.206+r*cos(a),y,1.79+r*sin(a))
   m.face('Cap',p(t0,1.528,-.121),p(t0,1.751,-.121),p(t1,1.751,-.121),p(t1,1.528,-.121))
   m.face('Nickel',p(t1,1.528,-.121),p(t0,1.528,-.121),p(t0,1.528,.244),p(t1,1.528,.244))
   m.face('Deyi',p(t0,1.75,-.121),p(t1,1.75,-.121),p(t1,1.75,.244),p(t0,1.75,.244))
  for r in (.38,.432):m.line([(.796+r*cos(t),-.042,3.08+r*sin(t)) for t in np.linspace(0,2*pi,33)],.029,.027,'Cap')
  label('沁',.814,-.069,3.031,.522,'Cap',parent=f,script=True,group='dorm')
  label('沁园书院  2014',.813,-.036,1.081,.622,'RockWhite',parent=f,group='dorm')
  m.line([(-1.331,-.073,1.471),(-.36,-.073,2.328),(.22,-.073,2.013),(.854,-.073,2.471),(1.532,-.073,2.06),(2.178,-.073,2.331),(2.989,-.073,1.508)],.034,.044,'Banner7')
  for t in (1,-1):
   for j in range(4):m.box(4.78+t*.835,.404+j*.357,.094,.092,.096,3.077,'Coffee')
  blocker('D-QG',.726,.124,.0,4.945,.481,3.861,parent=f)
def cheng():
 # Slatted bracket facade along the southwestern group
 f=(*pos(721.,1704.),15.244,133.)
 with Mesh('澄园书院 · 石廊','dorm/澄园',f) as m:
  m.box(.0,-7.669,-.52,27.184,6.448,.851,'StoneBorder')
  for j in range(5):m.box(0,-11.018-.373*j,-1.214,25.17,.403,1.521-.137*j,'MusicStone')
  m.box(0,-7.973,3.311,26.818,3.592,.21,'Nickel')
  m.box(0,-9.184,3.449,26.943,1.172,1.881,'MusicStone')
  for j in range(7):m.box(0,-9.793,3.548+j*.281,26.949,.085,.028,'Edge')
  m.box(0,-9.239,5.289,27.09,1.309,.169,'Cap')
  label('澄 园 书 院',0,-9.87,4.353,1.239,'BlueSign',parent=f,group='dorm',script=True)
  for i in range(7):
   x=(i-3)*4.341
   m.box(x,-9.255,.26,.498,.516,3.313,'MusicStone')
   m.box(x,-9.262,.276,.629,.635,.32,'StoneBorder')
   if i==6:continue
   m.box(x+2.164,-6.719,.241,3.997,.192,3.029,'RoomDark')
   for k in range(3):m.box(x+1.142+k*1.041,-6.841,.329,.067,.082,2.921,'Alu')
   m.pillar(x+2.161,-8.021,3.071,.168,.257,'Lantern')
  for s in (-1,1):
   for j in range(4):
    instance('topiary',(8.04+1.691*j)*s,-12.767,-.284,(1.181,.838,.976),parent=f,group='plants/澄园')
  lamp('澄园 · 廊灯',0,-7.342,3.106,134,r=.698,parent=f)
def entries():
 ze();qin();cheng()

