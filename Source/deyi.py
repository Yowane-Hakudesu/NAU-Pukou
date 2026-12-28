"""Deyi library. Survey frame fitted to roof, southeast atrium facing the lake."""
from geom import *
F=6.42
# all heights refer to main entrance slab
def build():
 base=catalog('LIB-01','得一图书馆','library',1023,1177,F,94,91,36.19,0,'4–5','A','东翼、南翼分层，东南门厅双层通高。几何据实拍、校方航拍及屋顶轮廓拟合。')
 mesh=lambda title,bv=0:Mesh('得一 · '+title,'library',base,bv,code='LIB-01')
 win=['RoomBlue','RoomDark','RoomPale','RoomWarm','RoomGrey']
 rr=random.Random(117)
 def room():return rr.choices(win,[20,19,19,12,30])[0]
 def plane(m,x,y,z,w,h,mat,a=0,off=0):
  X,Y=at(x,y,a,0,-off)
  u,v=rot(w*.5,0,a)
  m.face(mat,(X-u,Y-v,z),(X+u,Y+v,z),(X+u,Y+v,z+h),(X-u,Y-v,z+h))
 def bay(m,x,y,z,w,h,a=0,nx=5,ny=4,inset=.29,frame='Alu',style=None):
  # Frame in local XY. The glass sits behind a stone reveal.
  mat=style or room()
  plane(m,x,y,z,w,h,mat,a,.027)
  def bar(q,t,W,D,H,ma,off):
   p=at(x,y,a,q,-off);m.box(*p,z+t,W,D,H,ma,a)
  for q in [-1,1]:bar(q*(w/2+.11),-.12,.26,inset,h+.24,'Deyi',.5*inset)
  bar(0,-.16,w+.48,inset+.12,.18,'Cap',inset*.5)
  bar(0,h-.02,w+.45,inset,.17,'Deyi',inset*.5)
  for q in evenly(-w/2,w/2,nx):bar(q,0,.056,.085,h,frame,.075)
  for t in evenly(0,h,ny):bar(0,t-.027,w,.075,.054,frame,.077)
  if mat in ('RoomGrey','RoomPale') and w>1.4:
   bar(-w*.30,0,.045,.08,h,frame,.082)
   for j in range(4):
    bar(w*.2,h*(.97-j*.03),w*.54,.018,.034,'Screen',.046)
 def tower(name,x,y,w,d,h,pitch=False,windows=True):
  with mesh(name+' · 石材和叠檐',.024) as m:
   b=h-4.0
   m.box(x,y,-.6,w,d,b+.6,'Deyi')
   m.box(x,y,b,w-.26,d-.26,3.6,'Lime')
   m.box(x,y,b-.16,w+.2,d+.2,.21,'Edge')
   for j in range(9):
    m.box(x,y,b+.23+j*.358,w-.04,d-.04,.123,'Cap')
   for dz,extra,dh,mt in [(3.45,.3,.13,'Steel'),(3.58,.65,.32,'Cap'),(3.9,.79,.1,'Zinc')]:
    m.box(x,y,b+dz,w+extra,d+extra,dh,mt)
   if pitch:
    m.box(x,y,h-.22,w+1.86,d+1.86,.2,'Cap')
    m.roof(x,y,h-.02,w+1.96,d+1.96,2.72,'Slate',ridge=0)
   else:
    m.box(x,y,h,w-.52,d-.52,.037,'RoofDark')
    for i in (-1,1):
     m.box(x+i*(w/2-.18),y,h,.26,d,.26,'Zinc')
     m.box(x,y+i*(d/2-.16),h,w,.28,.26,'Zinc')
     m.box(x+i*w/5,y,h,.065,d-.45,.12,'Steel')
     m.box(x,y+i*d/5,h,w-.4,.065,.12,'Steel')
  with mesh(name+' · 菱格窗') as m:
   for a in [0,90,180,270]:
    L=(w if a%180==0 else d)
    dist=(d if a%180==0 else w)*.5
    X,Y=at(x,y,a,0,-dist)
    bay(m,X,Y,b-.44,2.92,3.54,a,4,3,.142,'Steel','RoomDark')
    pp=lambda i,j:(*at(X,Y,a,i,-.18),b+j)
    m.line([pp(u,v)for u,v in [(0,-.12),(1.4,1.28),(0,2.68),(-1.4,1.28),(0,-.12)]],.041,.043,'Nickel')
    for t in [-1,0,1]:
     u,v=at(X,Y,a,t*L*.24,0)
     bay(m,u,v,b-5.27,.48,2.65,a,1,1,.16,'Steel','RoofDark')
    if windows:
     low=4.29;up=b-6.98
     for k in range(3):
      gap=(up-low)/3
      bay(m,X,Y,low+k*gap,L*.545,gap-.62,a,6,4,.49,'Nickel')
      if k<2:
       m.box(*at(X,Y,a,0,-.22),low+(k+1)*gap-.66,L*.553,.38,.69,'Spandrel',a)
     m.box(*at(X,Y,a,0,-.16),3.9,L+.12,.39,.2,'Edge',a)
     for t in [-1,1]:
      p,q=at(X,Y,a,t*L*.224,0);bay(m,p,q,.12,1.14,3.05,a,1,2,.25)
     m.box(*at(X,Y,a,0,-.12),.03,L*.304,.24,3.48,'Deyi',a)
     q=lambda u,v:(*at(X,Y,a,u,-.29),v)
     m.face('Sand',q(-.87,2.62),q(0,1.75),q(.87,2.62),q(0,3.49))
     m.line([q(-.87,2.62),q(0,1.75),q(.87,2.62),q(0,3.49),q(-.87,2.62)],.04,.065,'Golden')
    else:
     for k in range(4):
      bay(m,X,Y,.55+4.43*k,L*.62,3.36,a,4,3,.32)
   if not pitch:
    m.pillar(x-.5,y+1,h,.046,1.16,'Alu',8)
    m.pillar(x-.5,y+1,h+1.16,.015,.83,'Nickel',6)
  blocker(name,x,y,-.6,w,d,h+.6,parent=base)
 tower('东南角塔',37.51,-.02,12.93,13.82,29.28)
 tower('西南角塔',-36.58,-19.3,11.95,12.9,27.44,False,False)
 tower('西北角塔',-38.2,25.5,12.16,12.6,26.2,False,False)
 tower('中庭方亭',-14.45,4.34,10.74,11.28,33.47,True,False)
 # the high arc and the lower arc have different clerestory and balcony levels
 def wing(name,arc0,arc1,R,H,floors,bays,poly_extra,inner):
  angs=evenly(arc0,arc1,bays);A=arc1-arc0
  sections=bays*3
  with mesh(name+' · 主体') as m:
   poly=ring(R-.75,arc0,arc1,sections)+poly_extra
   m.prism(poly,-.85,H-2.9,'Academy','RoofFelt',True)
   m.prism(ring(R-1.73,arc0,arc1,sections)+inner,H-3.76,3.49,'RoomDark','RoofFelt')
   m.arc(0,0,-.52,R-.84,R+.03,arc0,arc1,4.48,'Deyi',sections)
   m.arc(0,0,3.88,R-.84,R+.38,arc0,arc1,.29,'Edge',sections)
   m.arc(0,0,4.1,R-.87,R+.05,arc0,arc1,.28,'Cap',sections)
   m.arc(0,0,H-4.21,R-.84,R+.08,arc0,arc1,1.56,'Cap',sections)
   for z,rin,rout,ht,ma in [(H-.74,R-2,R+1.55,.22,'Lime'),(H-.52,R-2,R+1.82,.49,'Cap'),(H-.03,R-2,R+1.74,.1,'Zinc')]:
    m.arc(0,0,z,rin,rout,arc0,arc1,ht,ma,sections)
   m.arc(0,0,H+.04,R-1.84,R+1.66,arc0,arc1,.075,'Slate',sections,slope=1.04)
   m.arc(0,0,H-.34,R-1.98,R-1.83,arc0,arc1,1.6,'Cap',sections)
   for angle in evenly(arc0,arc1,sections):
    m.beam((*pol(R+1.69,angle),H+.16),(*pol(R-1.86,angle),H+1.197),.036,.05,'Zinc')
   for j in range(1,7):
    r=R+1.68-j*.5
    m.arc(0,0,H+.11+j*.15,r-.045,r+.045,arc0,arc1,.043,'Zinc',sections)
  with mesh(name+' · 通高竖窗') as m:
   gap=radians(A)*R/bays
   for i,(a,b) in enumerate(zip(angs,angs[1:])):
    ang=(a+b)*.5;theta=ang+90
    X,Y=pol(R-.57,ang)
    w=gap*.68
    if i in [0,bays-1]:w=gap*.4
    step=(H-8.5)/floors
    for k in range(floors):
     z=4.28+k*step
     bay(m,X,Y,z,w,step-.61,theta,max(2,round(w/.92)),4,.267,'Nickel')
     m.box(*pol(R-.365,ang),z+step-.63,w+.21,.14,.61,'Spandrel',theta)
    m.box(*pol(R-.3,a),4.1,gap*.375,.85,H-8.19,'Cap',a+90)
    m.box(*pol(R-.31,a),.03,gap*.46,.69,3.86,'Deyi',a+90)
    bay(m,*pol(R+.04,ang),.13,w*.92,3.28,theta,3,3,.175,'Steel')
    if i%2==0:
     m.pillar(*pol(R-.02,a),H-3.42,.276,2.98,'Cap',14)
     m.box(*pol(R+.077,a),H-3.62,1.16,.085,.65,'Steel',a+90)
     p=lambda u,v:(*at(*pol(R+.15,a),a+90,u,0),H+v)
     for sign in [-1,1]:m.beam(p(-.54*sign,-3.61),p(.54*sign,-2.95),.043,.043,'Nickel')
    else:m.box(*pol(R+.1,a),H-3.51,.52,.055,.32,'Sand',a+90)
    for ang2 in [ang,b]:
     m.box(*pol(R-1.63,ang2),H-2.7,.084,.14,1.99,'Alu',ang2+90)
   # parapet inset and balcony rail
   for k in range(2):m.arc(0,0,H-2.85+k*.31,R-.08,R,arc0,arc1,.048,'Zinc',sections,cap=False)
 wing('东北阅览翼',7.6,130.5,43.85,23.52,3,25,[(-26.78,14),(-5.55,14),(-5.55,-5.36),(29.7,-5.36),(29.7,5.8)],[(-26,15),(-4.9,15),(-4.9,-4.6),(29.5,-4.6),(29.5,5.94)])
 wing('南阅览翼',-145,-78,42.9,19.38,2,12,[(8.76,-5.5),(-34,-5.5) ],[(7.97,-6.15),(-33.6,-6.15)])

 # Southeast recess, clerestory and fan skylight
 T=48.05; A=T-90; R=31.9
 def entry(u,r):return at(0,0,T,u,-r)
 with mesh('直翼 · 矩形高窗与雨篷',.019) as m:
  m.box(4.2,-24,-.45,9.76,36.14,19.3,'Deyi')
  m.box(5.84,-23.7,18.77,7.88,37.5,.52,'Cap')
  m.box(7.33,-23.84,19.26,5.4,37.8,.17,'Zinc')
  m.box(5.87,-23.85,19.38,2.91,37.3,.72,'Slate')
  # a raised, dark standing-seam lip on the inner edge
  m.box(6.62,-23.89,19.79,1.34,37.37,.47,'Slate')
  m.box(9.12,-24,3.91,.46,36.28,.18,'Edge')
  for i in range(2):
   bay(m,9.11,-35.94,4.24+i*5.04,5.48,4.61,90,5,4,.41,'Nickel')
  m.box(9.34,-35.94,8.82,.19,5.56,.52,'Spandrel')
  for y in (-38.41,-36.05,-33.69):bay(m,9.1,y,15.58,.46,1.68,90,1,1,.16,'Zinc','RoofDark')
  for y in (-38.23,-33.7):bay(m,9.1,y,.08,1.21,3.14,90,1,2,.18,'Alu')
  m.box(9.18,-36,.03,.36,3.1,3.46,'Deyi')
  xc=lambda u,v:(9.39,-36+u,v)
  m.face('Sand',xc(-.91,2.47),xc(0,1.56),xc(.91,2.47),xc(0,3.38))
  m.line([xc(-.91,2.47),xc(0,1.56),xc(.91,2.47),xc(0,3.38),xc(-.91,2.47)],.043,.043,'Golden')
  m.box(12.95,-.28,-.59,36.7,10.95,23.41,'Academy')
  m.box(12.82,-5.36,22.78,37.86,2.65,.65,'Cap')
  m.box(12.82,-5.2,23.4,37.86,2.75,.19,'Zinc')
  for j in range(4):m.box(12.82,-6.35+j*.75,23.54+j*.213,37.86,.82,.244,'Slate')
  for x in evenly(-2.96,28.73,9):bay(m,x,-5.82,19.51,1.16,1.89,0,2,2,.14,'Alu')
  m.box(29.61,5.24,-.41,5.53,5.15,23.25,'Deyi')
 with mesh('扇面天窗 · 采光大厅') as m:
  aa,bb=-73.56,-10.35
  apex=(8.68,-5.61,19.28)
  for i,(a,b) in enumerate(zip(evenly(aa,bb,28),evenly(aa,bb,28)[1:])):
   p=(*pol(R-.12,a),17.97);q=(*pol(R-.12,b),17.97)
   m.face('Skyglass' if i%5 else 'Skyglass2',apex,p,q)
   m.beam(apex,p,.109,.083,'Alu')
   if not i%4:m.beam((apex[0],apex[1],apex[2]-.13),(p[0],p[1],p[2]-.17),.16,.33,'Steel')
  for j in range(1,6):
   k=j/6
   m.line([(apex[0]*(1-k)+x*k,apex[1]*(1-k)+y*k,19.3-1.31*k) for x,y in ring(R-.14,aa,bb,28)],.073,.076,'Alu')
  m.prism(ring(26.,aa,bb,32)+[(6,-4.3)],-.61,18.21,'Interior','Steel')
  for z in [0,4.23,8.63,13.13,16.58]:
   for a,b,r in [(aa,A-14.7,28.71),(A-14.7,A+14.7,26.88),(A+14.7,bb,28.71)]:
    m.arc(0,0,z-.31,25.6,r,a,b,.31,'FloorLight',24)
  for j,a in enumerate(evenly(aa,bb,42)[:-1]):
   b=a+(bb-aa)/42
   step=radians(b-a)
   middle=abs((a+b)/2-A)<13.
   for k,(lo,hi) in enumerate([(0,4.10),(4.1,8.79),(8.79,13.62),(13.62,16.77)]):
    if middle and k<3:continue
    g=R-.13
    if k==0:
     m.arc(0,0,-.39,R-.98,R+.06,a,b,4.48,'Deyi',1,close=False,cap=False)
     continue
    m.face('GlazeAtrium',(*pol(g,a),lo),(*pol(g,b),lo),(*pol(g,b),hi),(*pol(g,a),hi))
    mid=(a+b)*.5
    m.box(*pol(28.75,mid),lo,29*step+.013,.11,hi-lo,(['RoomGrey','RoomDark','RoomPale','RoomWarm','RoomDark','RoomGrey','RoomDark','RoomBlue','RoomWarm'][(j//4+2*k)%9]),mid+90)
    if (j+2*k)%5!=0:m.box(*pol(29.27,mid),hi-.47,.62,.13,.057,'Ceiling',mid+90)
    for ht in [lo,lo+(hi-lo)*.494,hi-.39]:
     m.box(*pol(g+.03,mid),ht,R*step+.016,.095,.054,'Zinc',mid+90)
    m.box(*pol(R-.085,a),lo,.061,.115,hi-lo,'Steel',a+90)
    m.box(*pol(R+.2,a),lo+.158,.096,.645,hi-lo-.082,'Silver',a+90)
    m.box(*pol(R+.508,a),lo+.12,.121,.056,hi-lo-.147,'Snow',a+90)
    m.beam((*pol(R-.05,a),lo-.05),(*pol(R+.51,a),lo+.39),.10,.105,'Alu')
  for a,b in [(aa,A-12.93),(A+12.93,bb)]:
   for z,h,mat in [(3.91,.43,'Edge'),(8.28,.79,'Spandrel')]:m.arc(0,0,z,R-.49,R+.017,a,b,h,mat,16)
   for ang in np.linspace(a+3.12,b-3.24,3):
    bay(m,*pol(R+.08,ang),.035,1.52,3.18,ang+90,2,3,.18,'Nickel')
  for z,h,mat in [(13.02,.73,'Spandrel'),(16.15,1.04,'Spandrel'),(17.19,.84,'Silver'),(17.97,.1,'Zinc')]:
   m.arc(0,0,z,R-.69,R+.08,aa,bb,h,mat,84)
  for a in evenly(aa,bb,42):m.box(*pol(R+.108,a),16.14,.049,.074,1.85,'Nickel',a+90)
 with mesh('东南门厅 · 圆柱与通高石框',.026) as m:
  def mb(u,r,z,w,d,h,mat):m.box(*entry(u,r),z,w,d,h,mat,T)
  mb(0,31,-.48,17.75,11.5,.47,'Paver')
  for sign in [-1,1]:
   mb(sign*7.15,30.64,-.1,.79,5.59,13.64,'Deyi')
   mb(sign*7.49,33.27,.05,.22,.36,13.5,'Edge')
   for level in (0,6.43):
    x,y=entry(sign*3.27,31.52)
    m.pillar(x,y,level,.502,6.04,'Deyi',32)
    m.pillar(x,y,level,.538,.17,'Cap',32)
    m.pillar(x,y,level+5.81,.535,.18,'Cap',32)
   mb(sign*7.42,31.26,.1,.13,.21,12.35,'Deyi')
  mb(0,30.62,12.67,15.07,5.58,.87,'Deyi')
  mb(0,30.66,5.93,13.98,5.75,.54,'Deyi')
  mb(0,30.72,6.48,13.88,5.78,.088,'Zinc')
  mb(0,30.62,5.8,13.82,5.56,.13,'Cap')
  mb(0,30.32,12.58,13.56,5.58,.08,'Lime')
  for z,h in [(0,5.88),(6.46,6.14)]:
   for j in range(9):
    x=-6.03+j*1.506
    mb(x,28.36,z,1.51,.061,h,'GlazeAtrium')
    mb(x,27.22,z,1.51,.075,h,'LobbyGold' if j not in [0,4,7,8] else 'RoomDark')
    mb(x-.75,28.43,z,.081,.169,h,'Steel')
    mb(x-.75,28.527,z,.039,.028,h,'Zinc')
    # Interior lintels, reflected decking, partial roller blinds.
    if z and j in (0,1,4,7):
     drop=[1.59,1.54,.8,.9,.86,.82,1.1,.64][j]
     mb(x,27.93,z+h-drop,1.47,.024,drop,'Screen' if j==4 else 'RoomPale')
     mb(x,27.97,z+h-drop-.02,1.47,.047,.034,'Nickel')
    if j%3:mb(x,27.98,z+h-.124,1.08,.18,.053,'Ceiling')
   for i in range(6):
    H=z+h*i/5.
    mb(0,28.47,H,13.56,.145,.079,'Steel')
    mb(0,28.55,H+.065,13.56,.019,.014,'Nickel')
   for x in [-5.6,-3.32,-1.17,1.17,3.32,5.6]:
    mb(x,31.3,z+h-.126,.33,.31,.064,'Ceiling')
    mb(x,29.7,z+h-.118,.23,.24,.036,'Ceiling')
  for x in (-2.4,-1.2,0,1.2,2.4):mb(x,28.64,0,.09,.16,2.54,'Silver')
  mb(0,28.67,2.54,4.93,.23,.14,'Alu')
  for x in (-1.8,-.6,.6,1.8):
   mb(x,28.54,.025,1.17,.044,2.448,'ClearStudy')
   mb(x,28.585,.936,1.17,.022,.059,'Nickel')
   mb(x,28.66,.021,1.16,.083,.13,'Silver')
  for x in [-1.31,-1.09,-.12,.12,1.09,1.31]:mb(x,28.86,.75,.038,.044,.71,'Nickel')
  for x in [-4.7,0,4.7]:
   lamp('门厅下照',*entry(x,31.38),5.42,175,(1,.59,.26),.44,(0,0,-1),1.63,base)
  for j in range(5):
   mb(0,36.24+j*.37,-.17*(j+1),17.76,.42,.173,'Paver')
   mb(0,36.44+j*.37,-.17*j-.043,17.79,.052,.046,'Edge')
  for sign in (-1,1):
   mb(12.1*sign,35.45,-.94,6.24,5.28,.42,'Granite')
   mb(12.1*sign,35.45,-.52,6.04,5.13,.014,'WaterStill')
   for t in (-1,1):
    mb(12.1*sign,35.45+t*2.52,-.53,6.18,.19,.106,'Edge')
    mb(12.1*sign+t*3.05,35.45,-.53,.18,5.18,.106,'Edge')
   mb(10.93*sign,34.58,-.48,3.64,3.55,.43,'Soil')
   instance('topiary',*entry(10.93*sign,34.58),-.18,(2.47,2.31,2.05),parent=base)
   lamp('树下洗墙',*entry(10.94*sign,37.6),.06,83,(1,.61,.31),.273,parent=base)
   lamp('门廊反射',*entry(7.29*sign,36.27),.17,154,(1,.645,.36),.18,(-.42,.4,.75),.28,base)
  # Low luminance warm grazing light on stone returns. Lighting design only.
  for i,(x,y,dx,dy) in enumerate([(46.15,-5.42,-.38,0),(46.15,4.69,-.38,0),(33.16,-9.01,0,.41),(42.12,-9.01,0,.41),(11.43,-39.75,-.41,0),(11.46,-31.79,-.4,0),(-.53,-44.67,0,.4),(-3.4,-35.01,0,.42),(-13.91,-43.72,.03,.43),(11.55,45.44,-.12,-.42)]):
   lamp('得一 · 柱脚泛光',x,y,.36,488,(1,.619,.316),.19,(dx,dy,1),.42,base)
  for x,y,z,dx,dy in [(37.56,-8.52,20.1,0,.51),(45.83,-.05,20.1,-.48,0),(-7.69,4.6,24.67,-.49,0),(-14.5,-3.08,24.67,0,.51)]:
   lamp('得一 · 塔楼洗墙',x,y,z,234,(1,.681,.431),.21,(dx,dy,1),1.15,base)
  blocker('LIB门廊',*entry(0,29),-.8,15,5.5,14,T,base)

 with mesh('中庭 · 连廊及屋顶') as m:
  m.box(-7.73,1.86,-.69,10.52,23.27,23.44,'Academy')
  m.box(-29.68,20.54,-.61,12.82,12.87,22.65,'Deyi')
  m.box(-35.67,4.27,-.76,7.1,33.51,20.11,'Deyi')
  m.box(-31.28,3.11,19.26,7.88,23.3,.27,'RoofFelt')
  m.box(-15.17,14.07,-.84,29.3,6.18,21.4,'Academy')
  m.box(-15,1.7,-.54,37,29.18,.53,'Paver')
  m.box(-15.85,2.86,-.02,24.62,13.36,.035,'RoofGarden')
  for i in range(12):
   m.box(-31.6,-8.4+i*1.84,19.48,7.2,.37,.27,'Cap')
  for a in [0,90,180,270]:
   p=lambda u,v:at(-20.9,2.51,a,u,v)
   for z in [3.78,8.08,12.38,16.68]:
    m.box(*p(0,-9.68),z,16.56,1.4,.24,'Cap',a)
    for i in range(-2,3):bay(m,*p(i*3.05,-9.93),z-3.32,2.45,3.11,a+180,3,3,.19,'Zinc')
   m.box(*p(0,-10.4),19.12,20.77,.36,.83,'Cap',a)
  for p,q,z,w,d in [(-19,-24,18.98,14,7),(8,25,23.16,18.45,7.54),(19,15.6,23.16,13.6,7.61),(-8,26,23.16,12,6),(-4,-14.6,18.9,18,5.65),(-3,-33,18.9,13,6.1)]:
   m.box(p,q,z-.16,w,d,.43,'StoneBorder')
   m.box(p,q,z+.31,w-.32,d-.52,.085,'RoofGarden')
  for p,q,z in [(15,4.11,23.23),(-23,-14,19.34)]:
   m.box(p,q,z-1,5.8,4.62,3.37,'Cap');m.box(p,q,z+2.37,6.12,4.95,.26,'Zinc')
   m.box(p,q-2.34,z+.73,1.65,.17,1.,'Steel')
   for j in range(7):m.box(p,q-2.43,z+.76+j*.13,1.69,.1,.048,'Nickel')
  for i in range(10):
   m.box(-2+i*1.22,8.61,22.72,.91,1.14,1.31,'Cap')
   m.pillar(-2+i*1.22,8.61,24.03,.35,.025,'Steel',14)
  for a in range(-118,-44,13):
   x,y=pol(30,a);m.box(x,y,18.9 if a<-78 else 19.1,1.49,.19,.13,'Zinc',a+90)
  for i in range(9):
   ang=i*14.84
   blocker('LIB东翼',*pol(31.4,ang),-.65,13.5,25.4,24.98,ang+90,base)
  for i in range(5):
   ang=-137+i*13.25
   blocker('LIB南翼',*pol(30.3,ang),-.65,13.5,25.4,20.35,ang+90,base)
  blocker('LIB中心',-8,0,-.7,60.1,39.7,22,0,base)
  for i in range(6):
   angle=-68+i*10.4
   blocker('LIB幕墙',*pol(25.55,angle),-.68,6.43,12.42,18.58,angle+90,base)
 # Northwest annex of the library and museum
 cat=catalog('CUL-01','审计博物馆 · 西北附馆','cultural',977.15,1123.61,4.87,35.74,47.51,19.74,0,4,'B','北侧附馆与得一楼相接，楼层和檐高按影像估算。')
 with Mesh('审计博物馆 · 西北附馆','cultural',cat,.018,code='CUL-01') as m:
  m.box(0,0,-1.17,34.28,46.34,18.85,'Academy')
  m.box(0,0,17.68,35.42,47.53,.61,'Cap')
  m.box(0,0,18.29,34.54,46.47,.23,'RoofGarden')
  m.box(0,-21.88,5.7,32.93,3.36,12.53,'Council')
  for a in [0,90,180,270]:
   u=34.3 if a%180==0 else 46.35;d=46.35 if a%180==0 else 34.31
   for j in range(4):
    for x in evenly(-u*.39,u*.39,(7 if u>40 else 5)):
     bay(m,*at(0,0,a,x,-d/2-.03),.63+4.23*j,3.61,2.89,a,4,3,.25,'Nickel')
   m.box(*at(0,0,a,0,-d/2),18.44,u+.3,.39,.71,'Lime',a)
  blocker('CUL-01',0,0,-1.15,34.3,46.35,20,0,cat)
 log('library')

