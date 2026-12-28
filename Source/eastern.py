"""Individual envelopes along the east administrative court.
The local building grid is registered on roof outlines. Facades hidden by trees
and unlabelled interiors are estimates, not records of construction.
"""
from architecture import *
def lightbay(m,p,a,ww,h,index=0,ver=3,hor=3):
 x,y,z=p
 plate(m,x,y,z,ww,h,window(),a)
 for t in evenly(-ww*.5,ww*.5,ver):
  m.box(*at(x,y,a,t,-.043),z,.048,.066,h,'Steel',a)
 for t in evenly(0,h,hor):
  m.box(*at(x,y,a,0,-.071),z+t-.027,ww+.043,.095,.054,'Nickel',a)
 m.box(*at(x,y,a,0,-.086),z-.112,ww+.221,.28,.12,'Cap',a)
 if index%3==0:
  for j in range(6):
   plate(m,*at(x,y,a,-ww*.31,-.077),z+h*.937-.042*j,.27*ww,.016,'Screen',a)
def panel(m,x,y,z,w,d,h,a=0,ma='Council'):
 envelope(m,x,y,z,w,d,h,ma,a)
 m.box(x,y,z-.16,w+.24,d+.24,.8,'Granite',a)
 for t in (0,180,90,270):
  L,R=(w,d)if not t%180 else(d,w)
  u=round(L/3.976);step=(L-1.28)/u;theta=t+a
  for j in range(3):
   level=z+4.177*j
   for k in range(u):
    s=step*(k-(u-1)/2)
    p=at(x,y,theta,s,-R/2-.051)
    lightbay(m,(*p,level+.992),theta,step-.098 if j>0 else step-.56,2.296,k,3,2)
   m.box(*at(x,y,theta,0,-R/2-.155),level+3.371,L+.541,.42,.872,ma,theta)
   m.box(*at(x,y,theta,0,-R/2-.228),level+4.21,L+.61,.48,.135,'Edge',theta)
 cornice(m,x,y,z+12.771,w,d,a,'hip',.82,1.273)
def east():
 with site('A-01','中和楼','admin',1338,1139,8.85,89.9,51.4,23.8,0,'3–5','B','按屋顶轮廓分开东办公翼、中央门厅、北连楼和西南弧段。南侧取材于校方夜景照片。') as m:
  m.box(-.37,-.76,-.84,81.4,35.03,.844,'Paver')
  m.box(8.35,15.71,-.856,48.5,23.31,.887,'Paver')
  m.box(8.35,15.71,-3.86,48.36,23.246,3.116,'StoneBorder')
  m.box(8.35,15.71,-.893,48.537,23.37,.15,'Cap')
  for L in range(17):
   m.box(-15.61+L*2.984,27.344,-3.66,.243,.294,3.218,'Concrete')
  m.box(-16.19,-18.87,-3.684,43.876,9.74,2.933,'Concrete')
  m.box(-16.19,-18.87,-.842,43.95,9.83,.88,'Paver')
  # East office band and northern connection.
  panel(m,18.77,-.2,0,28.9,14.86,12.69)
  panel(m,32.96,1.79,.013,7.87,17.21,12.68,ma='Deyi')
  hall(m,11.79,20.88,33.51,11.21,3,3.87,'school','Academy','flat')
  for x in [-3.24,21.25]:
   hall(m,x,9.62,6.872,9.63,3,3.62,'glass','Academy','flat',ends=False)
  # Entrance to the middle range, large roof returns over the end walls.
  envelope(m,-10.24,-1.828,0,28.63,18.25,17.34,'Council')
  cornice(m,-10.24,-1.828,17.37,28.63,18.25,0,'hip',1.11,1.311)
  for a in [0,90,180,270]:
   w,d=(28.63,18.25) if not a%180 else (18.25,28.63)
   for k in range(4):
    j0=k*4.133
    for i in range(6 if a%180==0 else 4):
     n=(6 if a%180==0 else 4)
     if a==90 and i<2:continue
     X,Y=at(-10.24,-1.828,a,(i-(n-1)/2)*(w-3.73)/n,-d*.5-.067)
     lightbay(m,(X,Y,j0+.932),a,2.79,2.54,k+i,3,3)
    if a!=90:m.box(*at(-10.24,-1.828,a,0,-d/2-.076),j0+3.652,w+.442,.37,.155,'Cap',a)
  # Narrow vertical glazing. Two grille levels and three stone jambs.
  envelope(m,-17.97,-8.671,0,11.58,13.67,21.097,'Council')
  for u in (-22.901,-18.047,-13.299):
   m.box(u,-15.673,4.31,.678,.931,16.26,'Deyi')
  for u in (-20.432,-15.714):
   for k in range(4):
    lightbay(m,(u,-15.591,4.92+3.796*k),0,3.869,3.42,k,4,3)
  cornice(m,-17.97,-8.671,21.033,11.58,13.67,0,'hip',1.382,1.738)
  portico(m,-17.961,-15.426,15.57,5.394,'',ma='Council',wide=True)
  for u in (-22.,-17.961,-13.89):
   lamp('中和 · 雨篷',u,-17.992,4.45,91,(1,.687,.346),.361,(0,0,-1),.699,m.frame)
  # The university photograph shows an unglazed gable carrying the name.
  m.box(4.238,-8.628,.019,.354,4.78,17.21,'Council')
  m.box(4.312,-8.628,.014,.418,4.82,4.191,'Deyi')
  label('中和楼',4.48,-8.65,11.847,1.353,'Ink',90,True,m.frame,True,'admin')
  lamp('中和 · 山墙',7.522,-10.428,.736,291,(1,.59,.247),.29,(-.45,.139,1),.629,m.frame)
  # Low SW extension, rounded covered way on the wooded downhill side.
  hall(m,-30.512,-2.024,10.274,15.34,3,3.79,'glass','Council','hip')
  for j in range(3):
   h=3.866*j
   a=28.61;X,Y=-37.621,-14.629
   m.box(X,Y,h-.163,12.48,8.63,.416,'Edge',a)
   m.box(X,Y,h+.076,12.28,8.51,3.622,'Council',a)
   for i in range(5):lightbay(m,(*at(X,Y,a,(i-2)*2.326,-4.31),h+.844),a,2.128,2.163,i)
   px,py=at(X,Y,a,-6.18,0)
   m.pillar(px,py,h,4.24,3.867,'Council',42)
   for aa in evenly(a+90,a+270,10)[:-1]:
    q=pol(4.28,aa+9,px,py)
    lightbay(m,(*q,h+.841),aa+99,1.263,2.257,1,2,2)
   m.arc(px,py,h+3.463,4.04,4.65,a+90,a+270,.401,'Edge',36)
   m.box(X,Y,h+3.524,12.658,9.081,.335,'Cap',a)
  m.pillar(px,py,11.616,4.637,.226,'Slate',44,3.991)
  m.pillar(px,py,-5.76,4.172,5.842,'StoneBorder',42)
  m.pillar(px,py,-.392,4.317,.317,'Cap',42)
  m.box(X,Y,-5.61,12.22,8.456,5.749,'Concrete',a)
  m.box(X,Y,-.457,12.56,8.696,.398,'StoneBorder',a)
  m.box(X,Y,11.592,12.919,9.203,.239,'Slate',a)
  blocker('A-01',X,Y,-.23,20.67,8.67,11.977,a,m.frame)
  for x in [-7.61,2.4,10.37,17.3,22.7,28.4,35.4]:
   y=-14.81 if x<4 else -10.71
   for j in range(3):
    instance('shrubC',x+j*.91,y,.04,1.62+(j%3)*.25,group='plants/中和庭院',parent=m.frame)
   if x in (10.37,28.4):instance('tree_B',x,y-2,.04,6.49,a=88,group='plants/中和庭院',parent=m.frame)
  for x in (-7.92,10.26,27.61):
   instance('pathpole',x,-17.92,-.117,a=0,group='street/路灯',parent=m.frame)
   lamp('双臂庭院灯',x,-17.92,3.54,67,(1,.65,.256),.216,parent=m.frame)
 import weiyu
 weiyu.build()
 with site('A-03','致明楼 · 浦电组团','admin',1486,1160.6,10.24,96.3,68.7,24.19,0,'4–5','C','依据两版校园图归入同一组。扇形翼、南侧横楼和西端楼梯间由屋顶轮廓拟合，名称与楼界待核。') as m:
  # The circular range has a round courtyard open to the sky. The curved frontage
  # is held by pale piers in the international students' campus illustration.
  X,Y=27,22.3
  m.box(-2.1,4.29,-1.29,74.18,44.79,1.314,'Paver')
  m.box(-19.85,-13.8,-1.232,36.42,22.43,1.267,'Paver',6)
  # Continuous circular plinth, drainage seam and marked panel bays.
  m.pillar(X,Y,-1.142,25.21,1.187,'Concrete',72)
  m.pillar(X,Y,-3.895,25.086,2.832,'StoneBorder',72)
  m.arc(X,Y,-.647,25.03,25.27,0,360,.095,'Cap',72)
  for a in evenly(-3,137,17):
   m.box(*pol(25.171,a,X,Y),-1.18,.189,.169,1.157,'Granite',a)
  for a in evenly(1,132,29):
   m.box(*pol(25.021,a,X,Y),.045,.069,1.611,.046,'Edge',a)
  m.arc(X,Y,.036,5.22,8.524,0,360,.103,'Granite',64)
  m.pillar(X,Y,.04,4.97,.219,'Grass',48)
  m.arc(X,Y,.19,4.87,5.29,0,360,.225,'Cap',58)
  instance('tree_B',X,Y,.231,10.312,153,group='plants/致明庭院',parent=m.frame)
  for k in range(16):
   instance('shrubC',*pol(3.898,k*22.5,X,Y),.241,1.438,k*18,group='plants/致明庭院',parent=m.frame)
  for j in range(5):
   h=4.052*j
   m.arc(X,Y,h-.24,9.98,23.49,-79,112,4.279,'Academy',56)
   m.arc(X,Y,h+.619,23.39,23.54,-79,112,2.764,'RoomBlue' if j!=0 else 'RoomGrey',54)
   m.arc(X,Y,h+3.53,23.41,23.854,-79,112,.539,'Cap',54)
   m.arc(X,Y,h+.929,9.91,10.17,-79,112,2.411,'RoomDark',40)
   for a in evenly(-79,112,24):
    m.box(*pol(23.721,a,X,Y),h+.034,.656,.963,4.014,'Lime',a)
    m.box(*pol(9.927,a,X,Y),h+.282,.256,.23,3.448,'Cap',a)
    if a<111:
     for b in [2.651,5.3]:
      m.box(*pol(23.562,a+b,X,Y),h+.6,.111,.079,2.851,'Alu',a+b)
     m.box(*pol(23.573,a+3.98,X,Y),h+2.59,.135,3.24,.075,'Nickel',a+3.98)
   for a in (-79,112):
    m.box(*pol(16.72,a,X,Y),h,13.82,.567,4.052,'Council',a)
   m.arc(X,Y,h+.022,7.71,10.27,-81,116,.29,'Lime',44)
   m.arc(X,Y,h+.921,7.76,7.82,-81,116,.117,'Nickel',44)
  m.arc(X,Y,20.22,9.41,24.21,-80,113,.628,'Deyi',66,top='RoofFelt',slope=.337)
  m.arc(X,Y,20.88,9.43,9.89,-80,113,.774,'Cap',42)
  m.arc(X,Y,20.85,23.65,24.24,-80,113,.448,'Cap',60)
  for a in evenly(-79,112,12):
   m.beam((*pol(9.43,a,X,Y),21.353),(*pol(24.12,a,X,Y),21.156),.331,.249,'Edge')
  for a in evenly(-71,104,11):blocker(m.code,*pol(16.72,a,X,Y),-.25,13.72,4.716,21.41,a,m.frame)
  hall(m,7.912,-5.19,43.28,15.54,4,3.963,'school','Academy','flat',9)
  hall(m,-16.62,-14.48,34.86,12.41,4,3.74,'glass','Deyi','flat',6)
  portico(m,-16.36,-20.687,11.47,4.5,a=6)
  # Taller stair landing and a ribbed skylight over the west range.
  hall(m,-24.96,12.849,20.272,16.931,5,3.859,'civic','Council','flat',8)
  stair_tower(m,-32.611,16.252,8.775,9.87,22.487,8,False,'Deyi',False)
  hall(m,-22.11,-.38,13.124,12.517,4,4.308,'glass','Deyi','flat',6)
  for f in (0,1):
   for i in range(18):
    k=i/18*pi;t=(i+1)/18*pi;cy=7.676+f*7.593
    P=lambda ang,s:(-24.758+s,cy-3.54*cos(ang),20.773+2.381*sin(ang))
    m.face('Skyglass',P(k,0),P(k,17.46),P(t,17.46),P(t,0))
    if i%3==0:m.beam(P(k,0),P(k,17.46),.105,.112,'Alu')
    for j in range(9):m.rod(P(k,j*2.172),P(t,j*2.172),.077,'Lime',5)
   m.box(-12.71,cy,.083,10.835,7.58,20.71,'Academy')
   for j in range(5):lightbay(m,(-7.237,cy,4.068*j+.748),90,5.933,2.619,j,5,3)
  for x in [-4,3.1,10.24]:
   instance('shrubB',x,6.21,.056,1.73,151,group='plants/致明庭院',parent=m.frame)
  lamp('致明 · 内庭',X,Y,7.1,190,(1,.741,.473),.63,parent=m.frame)
 with site('A-05','东区教学附楼','class',1548.4,1196.2,6.3,38.8,46.8,13.7,29,3,'C','依照屋顶与楼间步道推定的平行双翼。') as m:
  for j,(x,y,w,d) in enumerate([(-5.04,14.53,30.476,10.87),(9.1,-14.41,26.142,12.439)]):
   m.box(x,y,-.954,w+3.36,d+4.52,.979,'Paver')
   hall(m,x,y,w,d,3,3.65,'school','Academy','hip')
   if j==0:portico(m,2.68,y-d/2,8.01,3.73)
  m.box(8.81,0,-1.02,5.85,26.27,1.08,'Paver')
  m.box(8.81,0,3.31,4.83,20.08,.37,'Cap')
  for s in (-1,1):
   for k in range(6):m.pillar(8.81+s*2.142,(k-2.5)*3.18,.027,.18,3.31,'Lime',10)
   m.box(8.81+s*2.28,0,.047,.11,15.08,.76,'StoneBorder')
 with site('A-06','先锋润泽书局','cultural',1423,1250,6.1,34,32,12.31,6,2,'C','根据周边林下屋面拟合的双层主体、西北小楼、东廊和内院。门窗与瓦面推定。') as m:
  pad(m,28.28,29.09,'Granite',2.09)
  for j,(x,y,w,d,z,f,n,orientation) in enumerate([(-1.12,-9.959,27.78,9.274,0,4.049,2,0),(-4.5,7.095,11.1,11.188,0,4.061,2,0),(10.986,1.842,14.372,6.292,0,3.41,2,90)]):
   envelope(m,x,y,z,w,d,n*f+.427,'Lime',orientation)
   m.box(x,y,-.043,w+.253,d+.234,.718,'StoneBorder',orientation)
   for r in (0,90,180,270):
    a=r+orientation
    W,D=(w,d) if r%180==0 else(d,w)
    k=max(2,round(W/3.572))
    for i in range(k):
     u=(i-(k-1)/2)*(W-.84)/k
     if not j and not r and abs(u)<2.9:continue
     p=at(x,y,a,u,-D/2-.034);ww=(W-.916)/k*.656
     for q in range(n):
      h=f*q+.759;hh=f-1.243
      m.box(*p,h-.116,ww+.242,.251,hh+.238,'Edge',a)
      plate(m,*at(*p,a,0,-.147),h,ww,hh,'RoomWarm' if (q+i)%4==2 else 'RoomDark',a)
      for t in evenly(-ww*.5,ww*.5,3):m.box(*at(*p,a,t,-.174),h,.071,.098,hh,'RoofDark',a)
      for t in [0,hh*.71,hh]:m.box(*at(*p,a,0,-.196),h+t-.03,ww,.08,.064,'RoofDark',a)
      m.box(*at(*p,a,0,-.086),h-.11,ww+.472,.537,.123,'Granite',a)
    for u in (-W/2+.205,W/2-.205):m.box(*at(x,y,a,u,-D/2-.06),.43,.312,.182,f*n-.18,'StoneBorder',a)
    m.box(*at(x,y,a,0,-D/2-.069),f-.124,W+.5,.50,.271,'Cap',a)
    for u in evenly(-W/2+.127,W/2-.127,int(W/.445)):
     m.box(*at(x,y,a,u,-D/2-.53),f*n-.109,.103,1.005,.176,'Bench',a)
   cornice(m,x,y,f*n+.305,w,d,orientation,'hip',1.088,2.783 if j==1 else 2.198)
   if j==1:
    m.box(-4.5,7.095,11.516,1.68,1.64,.354,'RoofDark')
    m.roof(-4.5,7.095,11.855,2.037,2.041,.608,'Slate')
  # Deep timber shopfront and window displays.
  m.box(-1.12,-14.691,.129,6.3,.273,3.828,'RoomWarm')
  for i in range(6):m.box(-1.12+(i-2.5)*1.217,-14.847,.124,.115,.183,3.835,'Bench')
  m.box(-1.12,-15.534,3.788,7.527,2.328,.243,'Bench')
  m.roof(-1.12,-15.534,4.031,7.915,2.716,.618,'Slate')
  m.box(-1.12,-16.741,2.979,5.634,.184,.932,'Lime')
  label('先锋润泽书局',-1.12,-16.839,3.457,.63,'Ink',0,False,m.frame,True,'cultural')
  for s in (-1,1):
   m.box(-1.12+3.03*s,-16.404,.041,.218,.217,3.816,'Bench')
   lamp('书局暖灯',-1.12+2.31*s,-16.03,3.47,57,(1,.532,.237),.19,parent=m.frame)
  for i in range(3):m.box(-1.12,-15.527-i*.552,-.096,7.16,2.48,.493-i*.126,'Granite')
  m.box(-1.42,-1.756,.053,7.298,3.289,.43,'StoneBorder')
  m.box(-1.42,-1.756,.478,6.911,2.978,.052,'Soil')
  instance('tree_B',-1.742,-1.795,.489,8.664,121,group='plants/浚园书局',parent=m.frame)
  for i in range(5):instance('shrubB',-4.19+i*1.341,-2.095,.514,1.391,61*i,group='plants/浚园书局',parent=m.frame)
  for i in range(3):
   m.box(4.19,1.518+i*2.744,.024,.12,2.07,.442,'Steel')
   m.box(4.19,1.518+i*2.744,.466,.56,2.28,.126,'Bench')
 with site('A-07','金培中心','admin',1435.66,903.5,6.04,41.43,56.44,22.57,0,'3–5','B','按手绘校园图及遥感屋面刻画两座弧形连廊和两翼。') as m:
  m.box(0,0,-.938,40.71,55.76,.977,'Paver')
  hall(m,-6.34,-1.773,32.52,11.53,5,4.07,'civic','Council','flat',90)
  hall(m,1.883,1.962,21.3,9.61,4,3.968,'glass','Academy','flat',90)
  for X,Y,a,b,r,H in [(-8.21,-8.94,-90,5,20.89,5),(3.611,8.029,89,184,17.92,3)]:
   for j in range(H):
    z=j*4.048
    m.arc(X,Y,z-.314,r-11.681,r,a,b,4.379,'Council',28)
    m.arc(X,Y,z+.647,r-.121,r+.064,a,b,2.854,window(),27)
    m.arc(X,Y,z+3.585,r-.54,r+.436,a,b,.346,'Cap',27)
    for k in evenly(a,b,18):m.box(*pol(r+.201,k,X,Y),z+.102,.486,.318,3.553,'Lime',k)
   m.arc(X,Y,H*4.048,r-12.297,r+.542,a,b,.413,'Lime',30,top='Slate',slope=.872)
   m.arc(X,Y,H*4.048+1.197,r-11.076,r-10.641,a,b,.24,'Nickel',30)
   for k in evenly(a+7,b-7,6):blocker(m.code,*pol(r-5.4,k,X,Y),0,11.26,4.29,H*4.048,k,m.frame)
  hall(m,8.947,20.493,10.571,10.068,3,4.06,'school','Deyi','flat')
  hall(m,-15.483,-18.628,14.318,10.25,3,4.066,'school','Deyi','flat')
  portico(m,11.281,-11.43,8.62,4.324,a=61)
  for i in range(7):
   m.box(11.49,.357+(i-3)*2.302,14.717,.601,1.04,2.463,'Nickel')
   m.box(11.49,.357+(i-3)*2.302,17.12,12.26,1.97,.162,'Skyglass2')
   for x in [13.487,17.217]:m.pillar(x,.357+(i-3)*2.302,-.304,.142,17.442,'Cap',9)
 with site('A-09','致远楼 · 沁园教学组团','class',1597.76,1058.81,4.27,39.95,80.48,20.39,29,'4–5','C','与旧图上的浦新组团近似配准。依据校方四楼活动记录和新导览图推测教学用途，南北翼楼层与分界待测。') as m:
  pad(m,36.15,76.69,'Concrete',2.32)
  for i,(y,w,d,n) in enumerate([(27.92,38.873,20.24,4),(-4.978,31.287,19.441,4),(-27.49,36.016,18.379,5)]):
   hall(m,0,y,w,d,n,3.951,'school' if i!=1 else 'glass','Lime','flat')
   if i==2:portico(m,1.163,y-9.263,10.6,4.71)
   for x in evenly(-w*.4,w*.4,4):
    m.box(x,y,3.951*n+.896,.392,d-.145,.361,'Edge')
  hall(m,-16.662,1.27,42.37,5.157,4,3.79,'glass','Academy','flat',90,ends=False)
  for x in [9,12,15]:
   m.box(x,11.92,3.62,.147,18.587,.273,'Steel')
   for y in (7.61,16.91):m.pillar(x,y,.075,.128,3.573,'Steel',9)
  m.box(12,11.92,3.897,6.374,18.534,.136,'Skyglass')
  instance('tree_B',-5.71,11.02,.04,9.264,88,group='plants/致远内院',parent=m.frame)
  for u in range(5):instance('shrubC',u*2.08-10,12.232,.031,2.16,u*31,group='plants/致远内院',parent=m.frame)
 with site('A-23','沁园 · 临时配套用房','admin',1541.55,983.41,3.251,48.894,25.58,3.48,-59,1,'C','校方公告提到致远楼北侧单层临时办公楼。推测为院旁折形低楼，未核实现状和门牌。') as m:
  m.box(0,0,-.856,51.61,27.03,.904,'Paver')
  for x,y,w,d,a in [(0,-6.76,45.88,9.689,0),(-18.13,4.77,14.18,9.686,90)]:
   envelope(m,x,y,0,w,d,3.216,'LightWall',a)
   m.box(x,y,3.123,w+.72,d+.784,.211,'Slate',a)
   m.roof(x,y,3.329,w+.884,d+.805,.763,'Slate',a)
   for r in [a,a+180]:
    N=round(w/3.69)
    for j in range(N):
     p=at(x,y,r,(j-(N-1)*.5)*(w-.9)/N,-d/2-.067)
     if j%4==1:m.box(*p,.12,1.146,.214,2.332,'GlassDark',r)
     else:lightbay(m,(*p,.908),r,1.921,1.433,j,3,2)
    m.box(*at(x,y,r,0,-d/2-.291),2.891,w,.661,.243,'Cap',r)
  for y in (-.767,.699,2.373):
   for x in evenly(-16.,21.6,11):m.box(x,y,.056,3.26,.918,.053,'Granite')
  for radius in [5.826,6.836,7.846]:
   m.arc(1.41,10.28,.024,radius,radius+.92,300,436,.198+.241*(radius-5.82),'Paver',43)
