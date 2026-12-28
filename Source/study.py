"""Five-floor study model of the Deyi Library. Metric, same world frame as the campus.
The official library diagrams locate functions, not dimensions. Stairs, heights, framing,
furniture, offices and lighting are interpretations for gameplay prototyping.
Generates study.nau only. Run from the supplied CPython environment, not bpy.
"""
from geom import *
import shapely as sh
from shapely.geometry import Polygon,Point,box
import shapely.ops as ops
import math
BASE=6.42
HEIGHTS=[0.,4.23,8.63,13.13,17.68,22.72]
NOTES=[]
STAIRS=[]
ROOMS=[]
NAV=[]
rng=random.Random(1563)
U=rng.uniform
def segment(m,p,q,width,z,h,mat,co=False):
 x=(p[0]+q[0])/2;y=(p[1]+q[1])/2
 a=degrees(atan2(q[1]-p[1],q[0]-p[0]));w=hypot(p[0]-q[0],p[1]-q[1])
 if w<.003:return
 m.box(x,y,z,w,width,h,mat,a)
 if co:blocker('L'+m.group+'Wall',x,y,z,w,width,h,a,m.frame)
def slab(m,poly,z,t,ma='PearlFloor',side='Lime'):
 """Solid slab including holes. Each ring has its own side return."""
 if poly.is_empty:return
 if poly.geom_type in ['MultiPolygon','GeometryCollection']:
  for part in poly.geoms:slab(m,part,z,t,ma,side)
  return
 if poly.geom_type!='Polygon':return
 p=sh.orient_polygons(poly)
 rings=[p.exterior,*p.interiors]
 pts=[];ends=[]
 for r in rings:
  outline=list(r.coords)[:-1]
  pts+=outline;ends.append(len(pts))
  if t>0:
   for (a,b),(c,d) in zip(outline,outline[1:]+outline[:1]):
    m.face(side,(a,b,z-t),(c,d,z-t),(c,d,z),(a,b,z))
 idx=ear.triangulate_float64(np.array(pts,dtype=np.float64),np.array(ends,np.uint32))
 for i,j,k in idx.reshape(-1,3):
  m.face(ma,(*pts[i],z),(*pts[j],z),(*pts[k],z))
  if t>0:m.face(side,(*pts[k],z-t),(*pts[j],z-t),(*pts[i],z-t))
def balustrade(m,p,q,z=0,glass=True):
 L=hypot(q[0]-p[0],q[1]-p[1])
 if L<.1:return
 n=max(1,round(L/1.37))
 for t in evenly(0,1,n):
  x=p[0]*(1-t)+q[0]*t;y=p[1]*(1-t)+q[1]*t
  m.pillar(x,y,z,.028,1.059,'Steel',8)
  m.pillar(x,y,z,.063,.061,'Silver',8)
 if glass:segment(m,p,q,.018,z+.13,.855,'Frost')
 else:
  for a in (.16,.43,.72):segment(m,p,q,.019,z+a,.024,'Nickel')
 segment(m,p,q,.061,z+1.04,.058,'Maple')
def furniture():
 # A four-place reading table with divided task light, four separate bent-ply chairs.
 for kind in ('阅读席','电脑席','咖啡座'):
  with Mesh(kind,'proto',bevel=.0032) as m:
   cafe=kind=='咖啡座';pc=kind=='电脑席'
   if cafe:
    m.pillar(0,0,.716,.554,.049,'Porcelain',30)
    m.pillar(0,0,.047,.057,.672,'Steel',12)
    m.pillar(0,0,.012,.31,.036,'Nickel',26)
   else:
    for s in (-1,1):
     for d in (-1,1):
      m.box(s*1.07,d*.555,.011,.058,.058,.715,'Steel')
      m.box(s*1.07,d*.555,.001,.067,.067,.021,'Tyre')
     m.box(1.07*s,0,.651,.056,1.15,.057,'Steel')
    m.box(0,0,.689,2.42,1.33,.049,'Maple')
    m.box(0,0,.738,2.392,1.304,.004,'Birch')
    m.box(0,0,.742,2.292,.011,.282,'Frost')
    for s in (-1,1):m.box(s*.96,0,.742,.028,.055,.409,'Golden')
    m.box(0,0,1.15,2.252,.139,.056,'Steel')
    m.box(0,0,1.139,2.221,.131,.011,'DeskLum')
   for s in (-1,1):
    for u in ([0] if cafe else [-.589,.589]):
     V=.747 if cafe else .913
     def seat(dx,dy,z,w,d,h,mt):m.box(u+dx,s*(V+dy),z,w,d,h,mt)
     for a in (-1,1):
      for b in (-1,1):
       m.rod((u+a*.214,s*(V+b*.194),.014),(u+a*.163,s*(V+b*.152),.439),.016,'Steel',7)
      m.rod((u+a*.163,s*(V+.152),.424),(u+a*.165,s*(V+.221),.84),.017,'Nickel',7)
     seat(0,0,.423,.456,.425,.043,'Maple' if not cafe else 'RedSeat')
     seat(0,0,.467,.436,.413,.016,'SeatTan' if not cafe else 'RedSeat')
     seat(0,.203,.593,.433,.033,.223,'Maple' if not cafe else 'RedSeat')
     if pc:
      m.box(u,s*.181,.742,.246,.161,.012,'Tyre')
      m.box(u,s*.156,.751,.047,.039,.157,'Nickel')
      m.box(u,s*.179,.851,.511,.051,.308,'Steel')
      m.box(u,s*.206,.865,.48,.008,.28,'Display')
      m.box(u,s*.463,.746,.408,.141,.016,'Tyre')
      m.orb(u-.291*s,s*.46,.759,.038,.057,.022,'Black',8,4)
     elif not cafe:
      if s*u>0:
       m.box(u,s*.404,.745,.285,.207,.026,'Page',-9*s)
       m.box(u,s*.404,.771,.294,.214,.003,'Paper',-9*s)
       m.box(u-.198,s*.35,.748,.016,.174,.014,'Steel',-19*s)
      if u>.1:
       m.pillar(u+.39,s*.264,.744,.041,.183,'Mint',10,.035)
       m.pillar(u+.39,s*.264,.927,.036,.024,'Steel',10)
 # Two-sided stacks, varied book runs. Shared geometry keeps the library lightweight.
 for k in range(5):
  with Mesh('书架'+str(k),'proto') as m:
   for s in (-1,1):
    m.box(s*.924,0,.05,.041,.552,1.94,'Maple' if k%2==0 else 'Paper')
    m.box(s*.947,0,1.549,.006,.389,.157,'ShelfSign')
    for j in [0,1,2]:m.box(s*.951,0,1.57+j*.042,.007,.224+j*.033,.013,'Lime')
    m.box(s*.921,0,.012,.053,.553,.061,'Steel')
   m.box(0,0,.066,.033,.536,1.92,'Nickel')
   m.box(0,0,.053,1.83,.018,1.917,'Felt')
   for h in range(7):
    z=.078+h*.314
    m.box(0,0,z,1.84,.548,.026,'Paper')
    if h==6:break
    for s in (-1,1):
     x=-.892
     gap=U(.132,.441) if rng.random()<.36 else U(.024,.111)
     tint=rng.randrange(13)
     while x<.9-gap:
      if rng.random()<.57:tint=rng.randrange(13)
      w=min(.893-x,U(.029,.068));d=U(.134,.219);H=U(.185,.28)
      x0=x+.5*w;off=U(.035,.064)
      m.box(x0,s*(off+d/2),z+.026,w-.001,d,H,'Book'+str(tint))
      m.box(x0,s*(off+d+.002),z+.044,w*.91,.005,.031,'Page' if k!=1 else 'LabelRed')
      if rng.random()<.35:m.box(x0,s*(off+d+.001),z+.026+H*.783,w*.78,.005,.007,'Paper')
      x+=w
 # Common pot plant model with individual folded blades.
 with Mesh('绿植','proto') as m:
  m.pillar(0,0,0,.192,.365,'Porcelain',17,.246);m.pillar(0,0,.368,.229,.015,'Soil',17)
  for k in range(39):
   a=k*137.51;r=U(.127,.541);z=U(.533,1.12)+.386*(1.-r/.55)
   p=(0,0,.36);q=(*pol(.32*r,a),z-.116)
   m.rod(p,q,.008,'Leaf4',5)
   l=(*pol(.89*r,a-11),z);rgt=(*pol(.89*r,a+11),z);mid=(*pol(.88*r,a),z+.042);end=(*pol(1.24*r,a),z-.124)
   for side in [l,rgt]:
    m.face('Leaf'+str(k%5),q,mid,side);m.face('Leaf'+str(k%5),mid,end,side)


# Reading wings and the voids defined once so that adjacent storeys share their boundaries.
arcN=ring(43.85,7.6,130.5,50)
arcS=ring(42.9,-145,-78,24)
arcE=ring(31.9,-73.56,-10.35,42)
north=Polygon(arcN+[(-35.1,27.1),(-35.1,-5.73),(43.93,-5.73),(43.93,6.92)])
south=Polygon(arcS+[(8.92,-5.12),(-35.16,-5.12)])
east=Polygon(arcE+[(8.84,-5.63)])
west=box(-42.42,-25.18,-31.79,31.41)
annex=box(-64.27,30.28,-28.52,77.11)
patio=box(-31.62,-13.14,-4.06,10.82).difference(box(-14.8,-13.59,-3.6,3.83))
entrance_void=Polygon(ring(27.47,-69.7,-14.92,36)+[(10.27,-7.18)])
sta=[(-11.49,-7.99,0,5),(-37.82,-22.61,0,4),(38.56,-3.72,0,5),(-59.81,32.42,0,3)]
def stairs(m,ix,x,y,a,n,l,h):
 """Two equal flights. Entries on the south, landing on the north."""
 def p(u,v):return at(x,y,a,u,v)
 def pp(u,v,z):return (*p(u,v),z)
 z=m.frame[2];w=1.742;D=.303;steps=13
 rise=h/(2*steps);run=steps*D
 if l<n:
  for flight in [0,1]:
   f=1-2*flight
   u=-f*.979
   def yy(k):return run*flight+f*D*k
   for j in range(steps):
    zh=(flight*steps+j+1)*rise
    m.box(*p(u,yy(j+.5)),zh-rise-.115,w,D+.004,rise+.115,'PearlFloor',a)
    m.box(*p(u,yy(j+.094)),zh-.003,w,.053,.006,'Nickel',a)
   for s in (-1,1):
    u0=u+.814*s
    for j in range(0,14,2):
     zj=(flight*steps+j+1)*rise
     m.rod(pp(u0,yy(j+.2),zj),pp(u0,yy(j+.2),zj+.921),.018,'Steel',7)
    m.rod(pp(u0,yy(0),(steps*flight+.8)*rise+.94),pp(u0,yy(steps),h*(flight+1)*.5+rise*.8+.94),.029,'Maple',10)
   m.beam(pp(u,yy(0),h*flight*.5-.167),pp(u,yy(steps),h*(flight+1)*.5-.167),w,.115,'Lime')
   path=[pp(u,yy(0),z+h*flight*.5),pp(u,yy(steps),z+h*(flight+1)*.5)]
   STAIRS.append(dict(core=ix,level=l,steps=steps,width=w,rise=round(rise,4),line=path))
  m.box(*p(0,run+.938),h*.5-.204,3.85,1.88,.204,'PearlFloor',a)
  balustrade(m,p(-1.851,run+1.78),p(1.851,run+1.78),h*.5,False)
 if l>1:
  balustrade(m,p(-1.907,5.853),p(1.907,5.853))
  if l==n:balustrade(m,p(-1.898,-.013),p(-.025,-.013))
 for s in [-1,1]:
  segment(m,p(s*1.967,-.03),p(s*1.967,5.92),.146,0,h-.26,'Lime',True)
 segment(m,p(-1.989,5.95),p(1.989,5.95),.144,0,h-.26,'Lime',True)
 label(f'{l} F',*p(0,5.854),h*.5+1.44,.565,'BlueSign',a,parent=m.frame,group=m.group)
def shell(m,outline,h,l):
 # Matrix of repeating glazed bays in the reading arcs, clerestory around the lightwell.
 def bay(p,q,window=True,rw=.68,stop=False,door=False,pat=False):
  L=hypot(q[0]-p[0],q[1]-p[1]);e=.22
  if L<.035:return
  if not window or L<.56:
   segment(m,p,q,e,0,h-.235,'Academy',True);return
  def pick(t):return (p[0]*(1.-t)+q[0]*t,p[1]*(1.-t)+q[1]*t)
  p1=pick(.5-rw*.5);p2=pick(.5+rw*.5)
  z0=.116 if pat or door else .569
  height=h-.802-z0
  for a,b in ((p,p1),(p2,q)):segment(m,a,b,e,0,h-.244,'Lime' if pat else 'Deyi',True)
  if not door:
   segment(m,p1,p2,.211,0,z0,'Lime')
   segment(m,p1,p2,.317,z0-.053,.061,'Edge')
   segment(m,p1,p2,.013,z0,height,'ClearStudy')
   segment(m,p1,p2,.117,z0+height*.648,.047,'Nickel')
   segment(m,p1,p2,.084,z0+height*.892,.046,'Steel')
   if not stop:blocker('Curtain',*(pick(.5)),0,L*rw,.12,h-.294,degrees(atan2(q[1]-p[1],q[0]-p[0])),m.frame)
  else:segment(m,p1,p2,.047,2.857,h-3.672,'ClearStudy')
  segment(m,p1,p2,.212,z0+height,.554,'Lime')
  for t in evenly(0.,1.,max(1,round(rw*L/1.04))):
   if door and t>0 and t<1:continue
   x,y=pick(.5+rw*(t-.5));m.box(x,y,z0-.01,.067,.068,height+.02,'Steel')
 for path in outline.geoms if outline.geom_type=='MultiPolygon' else [outline]:
  for ri,r in enumerate([path.exterior,*path.interiors]):
   if ri:
    if Polygon(r).area<60:continue
   vs=list(r.coords)
   for p,q in zip(vs,vs[1:]):
    L=hypot(q[0]-p[0],q[1]-p[1])
    u,v=(p[0]+q[0])*.5,(p[1]+q[1])*.5
    if u>8.7 and v<-5.3 and hypot(u,v)>31.82 and hypot(u,v)<32.2 and ri==0:
     ang=degrees(atan2(v,u))
     if l==1 and abs(ang+41.95)<4.6:continue
     bay(p,q,True,.966,pat=True);continue
    if ri and u>8.9 and v<-6.9:
     if l<5:balustrade(m,p,q)
     continue
    if ri and u>-15 and v<4 and v>-13.23:
     bay(p,q,False);continue
    n=max(1,round(L/3.72))
    for j in range(n):
     def mid(t):return (p[0]+(q[0]-p[0])*t/n,p[1]+(q[1]-p[1])*t/n)
     cond=(L/n>.99)
     if l==5 and abs(v+5.73)<.2 and u>5:cond=True
     bay(mid(j),mid(j+1),cond,.71 if ri else .688,pat=bool(ri))
def portal(m,p,q,h,name='',a=0):
 """A partition with an open timber double door and glazed sidelights."""
 L=hypot(p[0]-q[0],p[1]-q[1]);w=5.9
 ang=degrees(atan2(q[1]-p[1],q[0]-p[0]))
 u=L*.5+a;pp=lambda x,y=0:at(*p,ang,x+u,y)
 b=lambda x,y,z,W,D,H,c:m.box(*pp(x,y),z,W,D,H,c,ang)
 for i,j in ((-u,-w*.5),(w*.5,L-u)):
  if j-i>.001:
   b(.5*(i+j),0,0,j-i,.218,h-.229,'Lime')
   b(.5*(i+j),0,.011,j-i,.236,.117,'InkMarble')
   blocker(name+'隔墙',*pp(.5*(i+j)),0,j-i,.2,h-.292,ang,m.frame)
 b(0,0,2.72,w,.212,h-2.96,'Lime');b(0,0,2.624,w,.146,.103,'Steel')
 for s in (-1,1):
  for t in (1.249,2.071,2.931):b(t*s,0,.01,.063,.127,2.63,'Steel')
  b(2.083*s,0,.02,1.656,.021,2.603,'ClearStudy')
  for z in (.34,1.063,2.288):b(2.071*s,0,z,1.654,.089,.084,'Steel')
  b(2.063*s,0,1.182,1.65,.028,.14,'Frost')
  # Open leaves fold inwards alongside the glazed sidelights.
  b(1.851*s,.145,.025,1.189,.063,2.54,'Maple')
  b(2.31*s,.092,.862,.038,.056,1.01,'Nickel')
  b(1.866*s,.183,.375,.54,.03,1.822,'Frost')
 b(3.353,-.122,.17,.766,.059,2.507,'PearlFloor')
 if name:
  label(name,*pp(3.354,-.161),1.65,min(.211,1.66/max(len(name),1)),'Ink',ang,vertical=True,parent=m.frame,group=m.group)
  ROOMS.append(dict(label=name,level=m.group,portal=(*pp(0),m.frame[2]),angle=ang))
 for s in [-1,1]:instance('绿植',*pp(4.16*s,-.571),.005,.91,group=m.group,parent=m.frame)


def desk(m):
 # Borrowing counter and black stone paving band inspired by the university's
 # orientation booklet. The lettering is new, excerpted from the public-domain Laozi.
 g=m.group;fr=m.frame
 def b(x,y,z,w,d,h,c):m.box(12.54+x,1.81+y,z,w,d,h,c)
 def tx(s,x,y,z,size,c,vert=False,book=False):
  label(s,12.54+x,1.81+y,z,size,c,0,vert,fr,book,g)
 b(0,.011,0,10.71,.173,3.81,'InkMarble')
 for k in range(22):
  x=(k-10.5)*.478
  b(x,-.083,.203,.472,.124,2.982,'Calligraphy')
  b(x+.236,-.149,.24,.006,.015,2.887,'Golden')
  line='古之善為道者微妙玄通深不可識夫唯不可識故強為之容豫兮若冬涉川猶兮若畏四鄰儼兮其若客渙兮若冰之將釋敦兮其若樸曠兮其若谷混兮其若濁孰能濁以靜之徐清孰能安以動之徐生保此道者不欲盈夫唯不盈故能蔽而新成昔之得一者天得一以清地得一以寧神得一以靈谷得一以盈萬物得一以生侯王得一以為天下正其致之一也天無以清將恐裂地無以寧將恐發神無以靈將恐歇谷無以盈將恐竭萬物無以生將恐滅侯王無以正將恐蹶故貴以賤為本高以下為基是以侯王自謂孤寡不穀此非以賤為本邪非乎故致數輿無輿不欲琭琭如玉珞珞如石'
  j=max(0,21-k)*11;column=(line+line)[j:j+11]
  tx(column,x,-.165,1.747,.173,'ScriptGold',True,False)
 for x in (-5.65,5.65,12.41):
  for i in range(6):b(x,-.837,i*.633,.619,2.062,.628,'Sienna')
 b(8.967,.015,0,6.58,.212,3.78,'Sienna')
 b(8.967,-.102,.25,5.75,.057,2.645,'Maple')
 b(9.,-.137,.955,2.42,.024,1.218,'Mint')
 b(9.,-.16,1.2,2.207,.015,.733,'Paper')
 for x,w in [(0,10.67),(9.027,6.073)]:
  b(x,-.89,3.397,w,1.965,.424,'Sienna')
  b(x,-1.665,2.849,w,.163,.535,'Mint')
  b(x,-1.695,2.794,w,.185,.056,'DeskLum')
  b(x,-.978,2.767,w,1.628,.042,'Lime')
  b(x,-1.787,3.367,w,.047,.027,'Golden')
  for i in range(int(w)+1):
   t=x-w*.453+i*(w*.906/int(w))
   m.pillar(12.54+t,1.32,2.744,.067,.047,'DeskLum',10)
   if i%2==1:lamp('借阅台 · 筒灯',12.54+t,1.357,2.71,18,(1.,.693,.378),.069,(0,.28,-1),.12,fr)
  lamp('借阅台 · 线灯',12.54+x,-.121,2.692,67,(1.,.799,.575),.271,(0,.282,-1),2.29,fr)
 for name,en,x in [('借 书 处','Borrowing  Desk',-2.86),('总 服 务 台','General  Desk',2.97),('咨 询 处','Information',9.12)]:
  tx(name,x,-1.769,3.173,.246,'Porcelain')
  tx(en,x,-1.769,2.956,.125,'Porcelain')
 for x,w in [(0,8.28),(9.27,4.78)]:
  b(x,-2.433,0,w,.773,.907,'InkMarble')
  b(x,-2.457,.905,w+.1,.831,.077,'InkMarble')
  b(x,-2.62,.017,w+.044,.476,.079,'Steel')
  blocker('服务台',12.54+x,1.81-2.44,0,w+.1,.814,.97,0,fr)
  for i in range(3 if x==0 else 1):
   xx=x-.25+i*2.12-(1.81 if x==0 else 0)
   b(xx,-2.4,.984,.34,.223,.035,'Tyre');b(xx,-2.4,1.008,.061,.052,.198,'Tyre')
   b(xx,-2.39,1.117,.531,.066,.354,'Steel');b(xx,-2.433,1.257,.102,.018,.029,'Nickel')
   b(xx+.37,-2.468,.988,.102,.22,.021,'Nickel')
   b(xx,-1.49,.431,.542,.55,.084,'Felt');b(xx,-1.2,.512,.543,.087,.553,'Felt')
   m.pillar(12.54+xx,.32,.034,.044,.41,'Nickel',10)
 b(-4.31,-2.392,.006,2.195,.935,.826,'PearlFloor')
 for k in range(4):b(-4.31,-2.39,.27+.074*k,2.205,.98,.057,'Nickel')
 for x in [-5.94,5.92,12.245]:instance('绿植',x+12.54,-.981,.006,.92,group=g,parent=fr)
 for x in (6.42,18.39,25.62):
  b(x-12.54,-3.61,.015,.244,.212,1.082,'Paper')
  b(x-12.54,-3.623,1.09,.251,.196,.31,'Steel')
  b(x-12.54,-3.723,1.12,.212,.015,.233,'Display')
  b(x-12.54,-3.613,0,.35,.31,.049,'Nickel')
def fitout(m,l,footprint,h):
 fr=m.frame;g=m.group
 northNames=['经典文献借阅室','专业图书借阅室','电子阅览室','综合书库（社会科学）','资料室']
 southNames=['新书借阅室','中文报刊阅览室','学科建设研究室','自然科学书库']
 portal(m,(4.12,3.16),(43.78,3.16),h,northNames[l-1],7.56)
 segment(m,(4.12,3.16),(4.12,43.56),.2,0,h-.246,'Lime',True)
 if l<5:
  portal(m,(-4.61,-17.478),(-34.82,-17.478),h,southNames[l-1],-8.15)
  segment(m,(-4.61,-17.478),(-4.61,-42.49),.216,0,h-.245,'Lime',True)
 if l<=3:
  segment(m,(-42.28,30.29),(-35.62,30.29),.19,0,h-.24,'Lime',True)
  segment(m,(-32.55,30.29),(-28.63,30.29),.19,0,h-.24,'Lime',True)
  label('基本书库' if l==1 else '电教中心',-34.17,30.163,2.89,.307,'Ink',parent=fr,group=g)
 if l==1:desk(m)
 if l==2:
  portal(m,(-34.74,-13.24),(-34.74,27.12),h,'咖啡厅',.89)
  m.box(-41.92,6.91,.127,.209,27.8,3.21,'RedSeat')
  for y in [-9.,-5.8,-2.6,.6,3.8,7.,10.2,13.4,16.6,19.8,23.]:
   for x in [-40.7,-37.61]:
    instance('咖啡座',x,y,.003,a=0,group=g,parent=fr)
    blocker('咖啡座',x,y,0,1.26,1.98,1.02,0,fr)
  m.box(-38.61,25.51,.007,5.76,.778,1.1,'Maple')
 if l in [1,2,3,4,5]:
  nm=['资源与服务','外文资料阅览室','中心机房','研究生阅览室','信息咨询部'][l-1]
  portal(m,(-27.67,14.92),(-4.63,14.92),h,nm)
  for a,b in [((-27.67,14.92),(-27.67,30.08)),((-4.63,14.92),(-4.63,30.08)),((-27.67,30.08),(-4.63,30.08))]:
   segment(m,a,b,.205,0,h-.244,'Lime',True)
 # Private rooms are schematic. Leave a continuous clear route in front of each door.
 occupied=[]
 def place(k,x,y,a=0):
  W,D=(1.94,.62) if k=='s' else (2.439,2.356)
  poly=Polygon(rect(x,y,W+.09,D+.107,a))
  if not footprint.contains(poly):return
  if any(oo.intersects(poly) for oo in occupied[-40:]):return
  if k=='s':key='书架'+str(rng.randint(0,4))
  else:key='电脑席' if k=='c' else '阅读席'
  instance(key,x,y,.004,a=a,group=g,parent=fr)
  blocker('SHELF' if k=='s' else 'TABLE',x,y,0,W,D,1.976 if k=='s' else 1.124,a,fr)
  occupied.append(poly)
 for x in [6.66,8.48,10.3,12.12,13.94,16.64,18.46,20.28,22.1,23.92,26.62]:
  for y in [6.19,8.27,10.35,12.43,16.62,18.7,20.78,22.86]:
   if l==3:
    if x in [6.66,10.3,13.94,18.46,22.1,26.62] and y in (6.19,10.35,16.62,20.78):place('c',x,y)
   else:place('s',x,y,90)
 for x in [6.93,10.94,14.95,18.96,22.97,26.98,31.1,35.11,39.12]:
  for y in [6.52,10.39,14.26,18.13,22,26.45,30.32,34.19,38.06,41.93]:
   if x<30 and y<24.01:continue
   if not (x==31.1 and y==6.52):place('c' if l==3 else 't',x,y)
 for y in [17.765,21.91,26.181]:
  for x in [-24.68,-20.81,-16.32,-12.38,-8.21]:
   if y<18 and x==-16.32:continue
   place('c' if l in [1,3] else 't',x,y)
 if l<5:
  for x in [-31.64,-29.74,-27.84,-25.94,-24.04,-22.14,-19.56,-17.66,-15.76]:
   for y in [-20.58,-22.59,-24.6,-26.61,-28.62]:
    if x< -26 and y<-25:continue
    place('s',x,y,90)
  for x in [-24.86,-20.84,-16.82,-12.8,-8.78]:
   for y in [-24.11,-27.82,-31.91,-35.89,-39.91]:
    if x<-14 and y>-30:continue
    place('t',x,y)
 if l<=3:
  for x in np.arange(-61.58,-30.22,3.91):
   for y in np.arange(40.93,76.2,3.754):
    if l==1:
     for d in (-.868,.868):place('s',x+d,y,90)
    else:place('c',x,y)
 # Floor number and low-profile lift door alongside the open lightwell.
 m.box(-5.671,-4.55,0,3.281,6.01,h-.241,'Deyi')
 blocker('电梯示意',-5.671,-4.55,0,3.281,6.01,h-.241,0,fr)
 for x in [-6.208,-5.135]:m.box(x,-7.59,.012,1.059,.094,2.51,'Nickel')
 m.box(-5.67,-7.67,2.584,.671,.041,.233,'Black')
 label(f'{l} F',-5.67,-7.71,2.701,.165,'DeskLum',parent=fr,group=g)
 for u in (-7.002,-4.311):m.box(u,-7.619,1.05,.138,.088,.336,'Steel')
 # Columns also define storage aisles. Exclude furniture and the interior atrium.
 for x in [-34.22,-26.83,-18.74,-10.62,-2.55,5.41,14.99,24.94,34.12]:
  for y in [-29.998,-16.15,-5.06,5.06,14.5,24.44,32.26]:
   if l==1 and y==-5.06 and x>3 and x<30:continue
   if not footprint.contains(Point(x,y)):continue
   if any(p.distance(Point(x,y))<.418 for p in occupied):continue
   if x<-7 and x>-15 and y<1 and y>-10:continue
   m.pillar(x,y,0,.258,h-.222,'PearlFloor',18)
   m.pillar(x,y,0,.27,.152,'InkMarble',18)
   m.pillar(x,y,h-.38,.36,.136,'Edge',18)
   blocker('立柱',x,y,0,.51,.51,h-.247,0,fr)
 for x,y in [(1,12.28),(1,22.568),(-2.475,-15.512),(-32.906,14.805),(33.32,1.269),(29.49,27.04),(-20.61,11.959)]:
  if not footprint.contains(Point(x,y)) or any(p.distance(Point(x,y))<.519 for p in occupied):continue
  instance('绿植',x,y,.019,U(.91,1.27),group=g,parent=fr)


def story(l):
 fr=(0.,0.,BASE+HEIGHTS[l-1],0)
 h=HEIGHTS[l]-HEIGHTS[l-1]
 g='L'+str(l)
 u=[north]
 if l<5:u.extend([west,south,east])
 else:u.extend([box(-34.64,-16.96,8.875,-5.15)])
 if l<4:u.append(annex)
 floor=sh.union_all(u).difference(patio)
 if l in [2,3,4]:floor=floor.difference(entrance_void)
 floor=sh.set_precision(floor,.001)
 clear=floor.buffer(-1.0)
 if l>1:
  for x,y,a,n in sta:
   if l<=n:
    opening=box(x-1.891,y-.013,x+1.891,y+5.879)
    assert floor.contains(opening),(g,x,y,'stair opening')
    floor=floor.difference(opening)
 for x,y,a,n in sta:
  if l<=n:clear=clear.difference(box(x-2.48,y-1.45,x+2.48,y+6.4))
 if l==5:clear=clear.difference(box(-34.61,-16.94,8.79,-5.91))
 # Cutouts are never filled by duplicate floor planes.
 NAV.append({'level':l,'z':fr[2],'area':round(floor.area,1),'plan':sh.geometry.mapping(floor)})
 with Mesh(f'{l}F · 楼板与楼梯洞口',g,fr) as m:
  slab(m,floor,0,.252,'PearlFloor')
  if l==1:
   band=box(1.57,-5.1,26.88,2.71).intersection(floor)
   slab(m,band,.005,0,'InkMarble')
   for y in [-5.56,-5.253]:m.box(14.56,y,.002,26.24,.054,.007,'InkMarble')
   for r in [13.1,13.36,24.87,25.21]:
    m.arc(0,0,.004,r-.061,r+.061,-70.48,-23.41,.008,'InkMarble',54)
   m.tile(17.82,-15.51,0.003,5.571,2.431,'Felt',48.05)
 with Mesh(f'{l}F · 采光井与外窗',g,fr) as m:shell(m,floor,h,l)
 with Mesh(f'{l}F · 双跑楼梯',g,fr) as m:
  for i,(x,y,a,n) in enumerate(sta):
   if l<=n:stairs(m,i,x,y,a,n,l,h)
 with Mesh(f'{l}F · 阅览室及总台',g,fr,.006) as m:fitout(m,l,clear,h)
 # The cutaway presentation hides lighting hardware with the ceiling above each level.
 with Mesh(f'{l}F · 顶部装饰与照明','Ceil'+str(l),fr) as m:
  for x in np.arange(-62,42,3.7):
   for y in np.arange(-40,76,3.86):
    if not clear.contains(Point(x,y)):continue
    if 8.8<x<32 and -30<y<-5.46:continue
    if x>2 and x<26 and y<2.48 and y>-6 and l==1:continue
    m.box(x,y,h-.338,1.291,.311,.084,'Alu')
    m.box(x,y,h-.348,1.192,.232,.021,'DeskLum')
  for x in [-56.,-42.,-29.,-15.,-2.1,12.,26.,37.]:
   for y in [-32.,-22.,-10.,.1,9.,20.,31.,42.,54.,66.]:
    if 7.61<x<32 and -30.1<y<-5.4:continue
    if not clear.contains(Point(x,y)):continue
    lamp('顶面漫射 '+str(l),x,y,h-.442,451,(1.,.856,.691),.232,(0,0,-1),4.611,fr)
  if l==1:
   m.box(15.89,-.985,3.844,21.63,6.47,.095,'Lime')
   for x in np.arange(6.,26.,1.372):
    for y in [-3.71,-1.86]:
     m.pillar(x,y,3.818,.093,.03,'DeskLum',12)
   for x in (6.25,11.91,16.118,21.612,25.802):
    lamp('总台泛光',x,-2.481,3.74,148,(1.,.794,.564),.168,(0,0,-1),1.681,fr)
  if l==4:
   for a in evenly(-72,-12,17):
    m.beam((8.929,-5.974,h-.341),(*pol(31.81,a),h-.341),.076,.127,'Silver')
  # Roof portion left exposed by the setbacks of the next storey.
  if l==3:slab(m,annex.difference(north),h,.248,'RoofFelt')
  if l==4:
   roof=floor.difference(north.union(box(-34.64,-16.96,8.875,-5.15)))
   slab(m,roof,h,.252,'RoofFelt')
   slab(m,entrance_void,h-.113,0,'ClearStudy')
  if l==5:slab(m,floor,h,.252,'RoofFelt')
 log(g,'area',round(floor.area,1),'m2')
def make():
 random.seed(12345)
 groups.clear()
 for n in range(1,6):groups['L'+str(n)]=f'{n:02}  得一楼 · {n}F'
 for n in range(1,6):groups['Ceil'+str(n)]=f'{5+n:02}  {n}F · 天花与灯具'
 groups.update(light='11  室内光源',cam='12  相机与太阳',proxy='13  游戏碰撞盒 · 默认隐藏',proto='14  家具原型 · 引用',outside='15  窗外环境 · 示意')
 start('study.nau')
 furniture()
 for l in range(1,6):story(l)
 with Mesh('窗外 · 草坡与天井','outside') as m:
  m.box(-19.181,-1.163,6.062,27.51,24.129,.257,'Paver')
  m.box(-22.57,-.36,6.318,10.64,13.513,.14,'Grass')
  for x in [-24.9,-22,-19.2]:
   instance('绿植',x,-4.09,6.45,1.38,group='outside')
   instance('绿植',x,3.09,6.45,1.92,group='outside')
 with Mesh('入口 · 外台阶','L1',(0.,0.,BASE,0)) as m:
  for j in range(4):m.box(*pol(32.079+.36*j,-41.95),-.162*(j+1),9.01,.369,.165,'Paver',48.05)
 context()
 route=dict(origin='same as NAU_Pukou.blend · metres ENU',floors=NAV,rooms=ROOMS,flights=STAIRS,
  note='按馆方楼层示意图推演。楼梯、隔断、家具、层高均为场景设计假设。')
 (ROOT/'Source'/'study_layout.json').write_text(json.dumps(route,ensure_ascii=False,indent=1),encoding='utf8')
 write_json('navigation.json',route)
 log('gross slab area',round(sum(o['area']for o in NAV),2))
 done('study_index.json')
def context():
 # Reuse the lake, terrain and everyday neighbourhood already fitted for the campus.
 # Copy the neutral mesh payload so the two blend files remain independently editable.
 import geom as gg
 f=zipfile.ZipFile(ROOT/'Source'/'geometry.nau')
 d=json.loads(f.read('scene.json'))
 chosen=set(['avenue0','avenue1','avenue2','willow','palm','conifer','topiary']+['wood'+str(i) for i in range(10)])
 for o in d['objects']:
  group=o['group'].split('/')[0]
  if group=='proto' and o['name']in chosen:pass
  elif group in ('class','water','admin'):pass
  elif group=='site' and o['nf']>410000:
   # TIN is clipped far outside the field of view. Keep the entrance floor clear.
   arr=np.load(ROOT/'Source'/'ground.npz');xy=arr['xy'];h=arr['z'].copy();idx=arr['f']
   mask=np.max(np.abs(xy),axis=1)<422
   sel=np.all(mask[idx],axis=1)
   adopt=idx[sel]
   inside=(xy[:,0]**2+xy[:,1]**2<45.61**2)|((xy[:,0]<-27)&(xy[:,0]>-65)&(xy[:,1]>29)&(xy[:,1]<78))
   h[inside]=np.minimum(h[inside],BASE-.254)
   new,inv=np.unique(adopt.ravel(),return_inverse=True)
   nv=np.column_stack((xy[new],h[new]))
   emit('窗外 · 局部地形','outside',(0,0,0,0),nv,np.full(len(adopt),3,'B'),inv,np.zeros(len(adopt),'B'),['Grass'],smooth=True)
   continue
  else:continue
  m=f.read(o['mesh']);o=dict(o);o['mesh']='mesh/%04d.bin'%len(objects)
  gg.file.writestr(o['mesh'],m);o['code']=None
  if group!='proto':o['group']='outside'
  objects.append(o)
 for key,group,points in d['instances']:
  if key not in chosen:continue
  for x,y,z,sx,sy,sz,a,*tilt in points:
   if max(abs(x),abs(y))>347 or x*x+y*y<46**2:continue
   instances[(key,'outside')].append((x,y,z,sx,sy,sz,a,*tilt))
 f.close()
if __name__=='__main__':make()
