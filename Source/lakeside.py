"""The lake edge was built directly in the east/north model frame.
Measurements are an image fit, the railings and planting are representative.
"""
from terrain import *
rr=random.Random(71228)
def rails(P,height,style='rail',lights=True,life=True):
 d=0
 for j,(p,q) in enumerate(zip(P,P[1:])):
  u=q[0]-p[0];v=q[1]-p[1];length=hypot(u,v)
  n=max(1,round(length/2.08));a=degrees(atan2(v,u))
  for i in range(n):
   x=p[0]+i/n*u;y=p[1]+i/n*v
   instance(style,x,y,height,(length/n,1.,1.),a,'water/桥栏')
   if life and d%17==6:instance('life',*at(x,y,a,.42,-.12),height+.721,1,a,'water/救生圈')
   if lights and d%6==1:
    instance('bollard',*at(x,y,a,.11,.27),height,.717,a,'water/桥灯')
    if d%12==1:lamp('栈桥低灯',*at(x,y,a,.15,.65),height+.58,11,(1,.51,.19),.26)
   d+=1
def footbridge():
 code='W-01'
 P=[pos19(x,y) for x,y in [(1049,641),(1116,641),(1163,590),(1253,597),(1394,563)]]
 width=6.65;h=1.172
 base=catalog(code,'润泽湖 · 折线栈桥','water',1138,1178,h,86.7,width,1.17,0,1,'A','路径按卫星影像拟合，立柱与栏杆分段按实拍补建。')
 L=LineString(P)
 full=L.buffer(width/2,join_style='mitre',cap_style='flat')
 edge=np.array(full.exterior.coords)
 G.protect(edge)
 with Mesh('湖桥 · 铺板、桩与边梁','water',code=code) as m:
  m.prism(list(full.exterior.coords),h-.42,.37,'Concrete','Deck',True)
  m.prism(list(full.buffer(-.08).exterior.coords),h-.051,.052,'Deck','Deck')
  L1=list(L.offset_curve(width/2-.084,join_style='mitre').coords)
  L2=list(L.offset_curve(-width/2+.084,join_style='mitre').coords)
  rails(L2,h);rails(list(reversed(L1)),h)
  for path in [L1,L2]:
   m.line([(*p,h-.09)for p in path],.161,.19,'Edge')
   m.line([(*p,h-.204)for p in path],.232,.061,'BridgeLine')
  for j in range(len(P)-1):
   p=P[j];q=P[j+1]
   dx=q[0]-p[0];dy=q[1]-p[1]
   a=degrees(atan2(dy,dx));length=hypot(dx,dy)
   mid=at(*p,a,length*.5,0)
   blocker('W-01',*mid,h-.32,length+.26,width,.32,a)
   for i in evenly(.36,length-.34,max(1,round(length/4.12))):
    x,y=at(*p,a,i,0)
    m.box(x,y,.58,.39,6.42,.38,'Steel',a)
    for k in [-1,1]:
     x,y=at(*p,a,i,k*2.4)
     m.pillar(x,y,-1.2,.21,1.89,'Concrete',10)
     m.pillar(x,y,.4,.24,.24,'Steel',10)
   for i in evenly(.81,length-.67,round(length/.25)):
    m.tile(*at(*p,a,i,0),h+.002,.011,width-.37,'Twig',a)
   for t in [-1,1]:m.box(*at(*p,a,length*.5,t*2.72),h-.021,length,.168,.029,'Wood',a)
  for i,(x,y) in enumerate([(114.,13.1),(116.,-9.32)]):
   m.pillar(x,y,-.67,3.21,1.02,'Shore',15,3.16)
   m.pillar(x,y,.34,2.81,.2,'Grass',18)
   for t in range(91):
    pt=pol(rr.uniform(2.56,3.27),t*3.96,x,y)
    instance('rush',*pt,rr.uniform(.01,.34),rr.uniform(.56,1.08),group='plants/水岸草丛')
   for j in range(41):
    a=360*j/41;r=rr.uniform(2.8,3.4);q=rr.uniform(.148,.53)
    m.orb(*pol(r,a,x,y),.12,q,q*.78,q*.67,'Shore',7,4,.27)
   for j in range(10):
    p=pol(rr.uniform(1.78,3.03),j*36,x,y)
    instance('shrubC',*p,.41,rr.uniform(.92,1.38))
   instance('willow',x,y,.45,10.46 if not i else 5.32)
   lamp('湖心树灯',x+.74,y-.93,.73,59,(1,.65,.31),.31)
  for q in [7.7,24.1,33.6,51.9,62,68,74.8]:
   u=L.interpolate(q)
   instance('walker'+str(rr.randrange(8)),u.x,u.y+rr.uniform(-1,1),h+.017,rr.uniform(.91,1.06),rr.choice([12,192]),'street/人物')
def terraces():
 with Mesh('得一 · 环路与入口铺地','site') as m:
  m.arc(0,0,4.55,40.7,55.2,-136,104,1.04,'Edge',156,top='Paver')
  m.arc(0,0,5.578,54.9,55.23,-113,96,.035,'StoneBorder',125)
  m.arc(0,0,5.573,49.,49.44,-113,82,.039,'Edge',112)
  m.prism([pol(47,-9),pol(48,-80),pol(31,-80),pol(31,-9)],5.16,.435,'Paver')
  m.box(1.89,55.7,4.24,42.33,17.26,1.03,'Paver')
  for y in range(3):
   m.box(.37,48.4+y*.38,5.18,33.41,.45,.39-.111*y,'Edge')
  for r in [39.4,41.,44.1,47.2,50.1,53.2]:
   m.arc(0,0,5.587,r-.042,r+.042,-70,-13,.014,'StoneBorder',54)
  for a in [-89,-77,-69,-17,-11,3,14,25,38,53,66,76]:
   x,y=pol(53.14,a)
   instance('bench',x,y,5.6,1,a+90,'street/座椅')
   if a%2:instance('bin',*pol(53.1,a+2),5.59,1,a+90,'street/垃圾桶')
   if a in [-77,-17,3,25,53,76]:instance('pathpole',*pol(54.73,a+1),5.62,1,a+90,'street/环馆步道')
 # align the east curve with the circular stepped gardens visible from the bridge
 with Mesh('东岸 · 下沉栈道及驳岸','water') as m:
  for ri,ro,h,mat in [(75.34,81.18,.9,'Granite'),(75.42,80.89,1.137,'Paver'),(80.51,81.07,1.166,'Edge')]:
   m.arc(0,0,-.91,ri,ro,-4.11,63.11,h+.91,'StoneBorder',98,top=mat)
  # Separate limestone blocks on the boardwalk end, with a darker splash course.
  m.arc(0,0,-.53,80.71,81.226,-4.11,63.11,.744,'WetSlate',112)
  m.arc(0,0,.209,80.73,81.216,-4.11,63.11,.873,'Deyi',112)
  m.arc(0,0,1.056,80.72,81.267,-4.11,63.11,.102,'Edge',112)
  for j,angle in enumerate(evenly(-4.,63.,47)):
   m.box(*pol(81.242,angle),-.29,.212,.184,1.38,'Cap',angle)
   m.box(*pol(81.284,angle),-.29,.126,.203,.52,'WetSlate',angle)
   if j%2==0:m.box(*pol(81.276,angle),.97,.231,.289,.109,'Edge',angle)
  rails(ring(80.8,-3.55,63.11,46),1.149)
  for i in range(29):
   a=-2+i*2.21
   m.pillar(*pol(80.,a),-.96,.19,1.47,'Concrete',9)
  for i in range(5):
   ri=55.86+i*4.09;ro=ri+4.15;z=5.325-i*.888
   for aa,bb in [(-2,14.51),(17.33,43.25),(46.32,63.24)]:
    m.arc(0,0,z-1.78,ri,ro,aa,bb,1.72,'Deyi',27,top='Grass')
    m.arc(0,0,z-1.61,ro-.13,ro+.16,aa,bb,1.68,'Deyi',27,top='Edge')
    m.arc(0,0,z-.06,ro-.245,ro+.29,aa,bb,.19,'Portal',27)
    m.arc(0,0,z-.23,ro+.13,ro+.185,aa,bb,.061,'Ribbon',27)
    for a in evenly(aa+.92,bb-1.07,round((bb-aa)/3.75)):
     X,Y=pol(ro-1.76,a+rr.uniform(-.28,.28))
     if i<4 and rr.random()>.36:
      instance('palm',X,Y,z-.31,rr.uniform(4.14,7.28) if i<3 else rr.uniform(3.04,4.39))
     else:
      r=rr.uniform(.73,1.39)
      instance('topiary',X,Y,z-.18,(r,r,r*1.05))
     instance('shrubB',*pol(ro-1.09,max(aa+.19,a-1.08)),z-.09,rr.uniform(.72,1.21))
     if i%2==0:instance('shrubC',*pol(ri+.88,a+.63),z-.12,rr.uniform(1.13,1.84))
   for ang in (15.93,44.79):
    for j in range(6):
     r=ri+j*4.09/6+.32
     m.box(*pol(r,ang),z-1.75,3.61,.72,1.84-.147*j,'Paver',ang+90)
    if i==2:lamp('台地小径',*pol(ro-1,ang),z+1.49,28,r=.55)
  # The upper terrace in the across-lake photograph has a continuous
  # broadleaf canopy behind the slender fan palms. Keep both stairways free.
  leaf_rng=random.Random(7143)
  u=leaf_rng.uniform
  beds='plants/得一东台地'
  for row,(r,z,h,angles) in enumerate([
    (56.845,5.12,6.47,[-.71,4.29,9.24,13.,18.74,23.04,28.21,32.88,37.3,41.67,48.3,52.45,57.6,61.84]),
    (63.17,4.18,4.49,[2.85,6.44,10.72,20.54,25.51,32.91,39.34,49.31,55.32,60.39]),
    (67.38,3.35,3.61,[.85,11.36,18.91,30.84,38.35,50.32,59.67])]):
   for j,a in enumerate(angles):
    ht=h*u(.87,1.21)
    x,y=pol(r+u(-.42,.28),a)
    key=leaf_rng.choice(['crown0','crown1','garden','crown2','tree_B'])
    instance(key,x,y,z,(ht*u(1.,1.27),ht*u(.96,1.26),ht),u(0,360),beds)
    for f in range(3):
     x,y=pol(r+u(-.48,.73),a+u(-1.06,1.58))
     instance('brush'+str(leaf_rng.choice([0,0,1,3])),x,y,z,u(.51,1.39),u(0,360),beds)
  for ang in [15.93,44.79]:
   for s in [-1,1]:
    P=[]
    for i in range(6):
     x,y=at(*pol(55.77+4.09*i,ang),ang,0,s*1.67)
     tz=5.4-i*.874
     m.pillar(x,y,tz-.15,.042,1.064,'Nickel',8)
     P.append((x,y,tz+.914))
    m.line(P,.063,.061,'Nickel')
    m.line([(x,y,z-.41)for x,y,z in P],.031,.028,'Silver')
  # central link from the building down to the zigzag boardwalk
  for j in range(28):
   x=54.42+j*.69
   z=5.579-j*.157
   m.box(x,-7.16,z-1.11,.74,6.19,1.114,'Paver')
   m.box(x+.33,-7.16,z-.058,.087,6.24,.066,'Edge')
  for y in [-10.14,-4.14]:
   m.beam((54.67,y,6.54),(73.55,y,2.17),.058,.056,'Nickel')
   for j in range(9):
    m.pillar(54.67+2.34*j,y,5.39-.54*j,.042,1.19,'Silver',7)
  m.box(75.25,-7.31,.43,4.52,6.34,.73,'Paver')
 # Shore facing the front lawn. Restrained irregular rocks, rushes and the willow at one end.
 with Mesh('情人坡 · 自然岸线','water') as m:
  # Cut a low rough bank exactly on the waterline. Dense Phragmites on wet pockets.
  last=None
  for j,a in enumerate(np.linspace(-65.55,-8.52,378)):
   lo=64.;hi=101.
   for it in range(12):
    mid=(lo+hi)*.5
    if G.sample(*pol(mid,a))>0:lo=mid
    else:hi=mid
   r=lo
   X,Y=pol(r+rr.uniform(-.11,.09),a)
   up=(X,Y,rr.uniform(.063,.172))
   low=(*pol(r+.156,a),-.142)
   back=(*pol(r-rr.uniform(.41,.65),a),.044)
   if last:
    m.face(rr.choice(['Loam','Shore','Earth']),last[1],low,up,last[0])
    m.face(rr.choice(['Loam','Shore','GrassDry']),last[0],up,back,last[2])
   last=up,low,back
   if rr.random()>.41:
    P=pol(r+rr.uniform(-.32,.14),a)
    m.orb(*P,rr.uniform(-.032,.024),rr.uniform(.09,.29),rr.uniform(.085,.27),rr.uniform(.061,.151),rr.choice(['Granite','Shore','Loam']),6,4,.32)
   weight=.54+.23*sin(j*.081)+.17*sin(j*.184)+.093*cos(j*.46)
   for i in range(4):
    if rr.random()>weight+.14:continue
    p=pol(r+rr.uniform(-.68,.23),a+rr.uniform(-.12,.12))
    z=G.sample(*p)
    H=rr.triangular(.14,.73,.45)*(weight+.41)
    if -.28<z<1.46:instance('rush',*p,z-.016,H,group='plants/水岸草丛')
   if a<-59.2 or a>-18.57 or -39<a<-37:
    if rr.random()<.37:instance('reed',X,Y,-.016,rr.uniform(.41,.96),group='plants/水岸草丛')
  # Sparse short blades give the clipped lawn a broken silhouette against the facade.
  for i in range(7300):
   a=rr.uniform(-70,-10.44);r=rr.uniform(55.49,90.02)
   x,y=pol(r,a);z=G.sample(x,y)
   if z>.05 and not G.roadmask[round(y)+G.size,round(x)+G.size] and y<-10.97:
    k=rr.uniform(.62,1.45)
    instance('shortgrass',x,y,z-.009,(k,k,rr.uniform(.49,.96)),group='plants/情人坡草坪')
  for x,y,h in [(78.17,-16.62,10.23),(75.17,-22.49,8.45),(37.15,-89.39,9.89),(35.21,-92.48,8.21)]:
   instance('willow',x,y,max(.043,G.sample(x,y)-.112),h)
   for i in range(16):
    p,q=pol(rr.uniform(1.1,5.86),i*22.5,x,y)
    z=G.sample(p,q)
    if z>-.16:instance('shrubC',p,q,z,rr.uniform(.58,1.27))
  for j,(x,y,h) in enumerate([(-47,-39,10.71),(-37,-48,11),(-33,-49,8.2),(-21,-53,10.45),(-58,6,13.),(-51,47,11.2),(38.,63.,9.),(32,65,8.7)]):
   z=G.sample(x,y)
   instance('tree_B' if j%2==0 else 'tree_A',x,y,z-.08,h)
def deck():
 t=(*axis(0,0),0.,45)
 catalog('W-02','南岸亲水平台','water',*pix(*axis(0,186.12)),1.194,31.54,17.86,1.18,45,1,'A','临水平台、花盆、步道灯与防滑纹。')
 with Mesh('观景台 · 防滑石铺与压顶','water',t) as m:
  m.box(0,-186.23,-.71,31.12,17.66,1.81,'Granite')
  m.box(0,-186.12,1.1,31.54,17.86,.094,'Paver')
  blocker('W-02',0,-186.23,-.71,31.12,17.65,1.91,parent=t)
  for i in range(-8,9):
   x=i*1.776
   m.box(x,-186.14,1.19,.247,17.52,.007,'StoneBorder')
   for j in range(6):
    m.box(x+(j-2.5)*.042,-186.14,1.194,.022,17.51,.007,'Edge')
  for y in np.arange(-194.34,-177.52,.82):m.tile(0,y,1.196,31.6,.008,'StoneBorder')
  m.box(0,-177.36,1.17,31.49,.61,.072,'Granite')
  for s in (-1,1):
   m.box(s*15.54,-186.16,1.17,.48,17.67,.075,'Granite')
   for y in (-178.97,-185.81,-192.65):
    instance('bollard',15.47*s,y,1.231,1,0,'water/亲水平台',t)
    lamp('台阶灯',15.37*s,y,2.01,8.4,r=.31,parent=t)
   for j in range(17):
    x=15.28*s;y=-179.65-j*.79
    instance('rush',x,y,1.066,rr.uniform(.52,1.31),parent=t)
   instance('bench',13.59*s,-191.47,1.223,1,90*s,'street/座椅',t)
  for x in (-12.6,-5.39,4.61,12.09):
   instance('bollard',x,-177.47,1.233,1,0,'water/亲水平台',t)
   lamp('水畔灯',x,-177.8,2.007,7.8,r=.19,parent=t)
  for x in [-10.45,-9.12,-8.52,7.73,8.22,10.94,13.65]:
   instance('reed',x,-177.17,1.198,rr.uniform(.83,1.48),parent=t)
  for j in range(133):
   x=-15.19+.229*j
   if min(abs(x-c) for c in [-12.6,-5.39,4.61,12.09])<.181:continue
   instance('flower'+str(rr.randrange(4)),x,-177.69+rr.uniform(-.026,.033),1.207,rr.uniform(.86,1.08),parent=t)
  for i in range(25):
   x=i*1.29-15.1
   m.pillar(x,-177.9,-1.1,.14,2.18,'Granite',10)
  m.box(0,-177.149,.22,31.32,.46,.93,'Granite')
  m.box(0,-177.094,1.139,31.26,.23,.027,'Soil')
  for i in range(160):
   x=-15.43+i*.194
   instance('rush',x,-177.028,1.068,rr.uniform(.34,.67),parent=t)
def build():
 terraces();footbridge();deck()
 log('Deyi shoreline')

