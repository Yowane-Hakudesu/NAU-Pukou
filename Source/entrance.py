"""Runze square, ceremonial axis, mirrored gate houses and inscribed boulder."""
from terrain import *
from architecture import plate,cornice
rr=random.Random(55391)
t=(*axis(0,0),0,45)
def platepos(x,y):return at(*t[:2],t[3],x,y)
def lawn(m,cx,cy,w,d,r,z):
 p=[]
 for x,y,a in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
  p.extend(ring(r,a,a+90,8,x+cx,y+cy))
 shape=Polygon(p)
 m.prism(p,z-.723,.782,'StoneBorder','Grass')
 m.prism(list(shape.buffer(-.32).exterior.coords),z+.045,.062,'Grass')
 for u,v in zip(p,p[1:]+[p[0]]):m.beam((*u,z+.09),(*v,z+.09),.24,.155,'Edge')
def inscription():
 code='G-01'
 c=axis(0,485.63);u,v=pix(*c)
 frame1=catalog(code,'南门 · 校名石','gate',u,v,.53,13.95,3.74,4.24,45,1,'A','石体轮廓按校园大门和校名石照片构建，字形按校方夜景照片提取为独立实体。')
 # A cut, near-planar front with a rough weathered back and double-peaked top.
 profile=[(-6.985,-.21),(6.91,-.21),(6.907,.125),(6.66,.721),(6.12,1.16),(5.68,1.59),(5.07,2.12),(4.14,2.63),(3.31,3.09),(2.32,3.51),(1.7,3.81),(.63,3.83),(-.54,3.76),(-1.86,4.19),(-2.69,4.06),(-3.8,3.81),(-5.17,3.36),(-5.92,2.91),(-6.43,2.11),(-6.78,1.44),(-6.96,.71)]
 with Mesh('校名石 · 原岩','gate',frame1,code=code) as m:
  L=LineString(profile+[profile[0]]).segmentize(.23)
  P=[(x+(0 if z<0 else rr.uniform(-.046,.046)),z+(0 if z<0 else rr.uniform(-.032,.032))) for x,z in list(L.coords)[:-1]]
  n=len(P)
  for k,(s,y,noise) in enumerate([(1.,0,0),(1.012,.28,.048),(.985,1.09,.125),(.946,2.22,.18),(.847,3.11,.138),(.653,3.65,.127),(.322,3.81,.076)]):
   for x,z in P:
    m.v.append((x*s+rr.uniform(-noise,noise),y+rr.uniform(-noise,noise),((z-1.25)*s+1.25)+rr.uniform(-noise,noise)))
   if k:
    for j in range(n):
     b=(j+1)%n;i=j+(k-1)*n;l=b+(k-1)*n
     m.idx('Boulder',i,i+n,l+n);m.idx('Boulder',l+n,l,i)
  for i,j,k in ear.triangulate_float64(np.asarray(P,'d'),np.array([n],np.uint32)).reshape(-1,3).tolist():
   m.idx('Boulder',i,j,k);m.idx('Boulder',6*n+k,6*n+j,6*n+i)
  blocker(code,0,1.42,0,12.74,3.2,3.61,parent=frame1)
 with Mesh('南京审计大学 · 鎏金题字','gate',frame1,.0011,code=code) as m:
  strokes=json.loads((ROOT/'Source'/'stone.json').read_text())
  for shape in strokes:
   outline=np.vstack(shape);n=len(outline);i=len(m.v)
   for y in [-.019,.012]:
    for x,z in outline:m.v.append((x,y,z))
   ends=np.cumsum(list(map(len,shape)),dtype=np.uint32)
   for a,b,c in ear.triangulate_float64(outline,ends).reshape(-1,3).tolist():
    m.idx('GoldLetter',i+a,i+b,i+c)
    m.idx('Gilt',i+c+n,i+b+n,i+a+n)
   start=0
   for end in ends.tolist():
    for k in range(start,end):
     p=i+k;q=i+(k+1 if k+1<end else start)
     m.idx('Golden',p,q,q+n,p+n)
    start=end
  for x in [-5.8,-2.08,1.86,5.44]:
   lamp('校名石洗墙',x,-1.66,.21,41,(1,.72,.43),.31,(0,1,.62),.28,frame1)
 with Mesh('镜池 · 黑石水庭','gate',t,code=code) as m:
  m.box(0,-480.44,-.75,21.18,46.37,.58,'Portal')
  m.box(0,-480.14,-.17,19.19,45.39,.66,'Fountain')
  m.box(0,-480.14,.47,19.15,45.34,.048,'WaterStill')
  for s in [-1,1]:
   m.box(s*9.63,-480.14,-.16,.107,45.54,.695,'Fountain')
   m.box(s*10.49,-480.14,-.1,.39,45.74,.094,'Portal')
   for j in range(22):
    m.box(s*9.99,-458.4-2.072*j,-.076,.33,2.04,.1,'StoneBorder')
  m.box(0,-502.78,.29,19.36,.11,.238,'Fountain')
  m.box(0,-502.97,.031,19.11,.06,.04,'Ribbon')
  lawn(m,0,-506.66,20.95,6.12,2.56,-.11)
  for x in np.arange(-9.8,9.81,.44):
   for j in range(9):
    if abs(x)>8.34 and j>5 and (abs(x)-8.34)**2+((j-5)*.56)**2>4.02:continue
    instance('salvia',x+rr.uniform(-.12,.12),-504.36-j*.53+rr.uniform(-.07,.07),-.051,rr.uniform(.74,1.15),parent=t)
  for s in [-1,1]:
   for j in range(82):instance('shrubB',10.063*s,-458.2-j*.536,-.128,.42,parent=t)
def gatehouses():
 for q,name in [(1,'东'),(-1,'西')]:
  c=axis(q*32.86,484.4);code='G-0'+str(2 if q==1 else 3)
  e=catalog(code,'南门 · '+name+'值班房','gate',*pix(*c),-.18,19.1,15.1,7.25,45,1,'B')
  with Mesh(name+'侧 · 门房及柱廊','gate',e,.016,code=code) as m:
   m.box(q*1.9,0,-.62,23.1,29.4,.64,'Paver')
   m.box(q*3.16,.36,0,10.41,12.56,4.65,'GlassDark')
   for s in [-1,1]:
    for j in range(6):m.box((j*1.89-1.48)*q,.36+s*6.311,.021,.11,.22,4.4,'Alu')
    m.box(q*3.26,.36+s*6.33,3.14,10.2,.14,.093,'Alu')
    m.box(q*3.29,.36+6.33*s,.023,10.29,.23,.43,'Portal')
    for z in [.11,3.1]:
     m.box(-2.15*q,0,z,.31,12.45,.146,'Alu')
    for j in range(4):m.box(-2.12*q,(j-1.5)*3,.052,.28,.137,4.61,'Silver')
   for x in [-7.82,7.82]:
    for y in [-5.83,5.83]:
     m.box(x,y,-.21,1.39,1.56,4.71,'Portal')
     for z,r,h in [(0,1.71,.47),(.47,1.61,.12),(3.93,1.61,.42),(4.34,1.84,.33)]:
      m.box(x,y,z,r,r+.14,h,'Edge' if h<.19 else 'Lime')
     for j in range(6):m.box(x,y,.91+j*.51,1.41,1.572,.027,'StoneBorder')
   m.box(0,0,4.4,17.65,13.23,.376,'Lime')
   cornice(m,0,0,4.96,17.1,13.3,0,'hip',1.22,2.15)
   for x in [-6,-3,0,3,6]:m.box(x,-6.88,4.51,1.12,.42,.062,'Ceiling')
   m.box(-4.31*q,.35,0,3.39,6.71,2.64,'Arena')
   m.box(-4.31*q,-3.04,.71,2.76,.14,1.57,'RoomDark')
   m.box(-4.31*q,.35,2.64,3.79,7.41,.24,'Zinc')
   lamp('门房庭灯',-4.49*q,-4.12,4.12,116,(1,.67,.35),.43,(0,0,-1),1.41,e)
   blocker(code,3.16*q,.36,0,10.41,12.56,4.63,parent=e)
   blocker(code,-4.31*q,.35,0,3.42,6.8,2.82,parent=e)
   for y in [-8,11]:
    x=-7.26*q
    m.pillar(x,y,0,.115,5.17,'Snow',8,.069)
    m.pillar(x,y,0,.23,.41,'Snow',10,.16)
    for l in range(5):
     a=l*90;dx,dy=pol(.57 if l<4 else 0,a)
     Z=5.66 if l<4 else 6.26
     m.rod((x,y,4.62),(x+dx,y+dy,Z-.18),.037,'Railing',8)
     m.orb(x+dx,y+dy,Z,.239,.239,.249,'Bulb',12,7)
    lamp('门前五球灯',x,y,5.43,128,(1,.77,.43),.71,parent=e)
  for i in range(11):
   p=axis(q*(44+rr.uniform(-1,6)),467.4+i*3.4)
   instance('tree_B' if i%3==1 else 'tree_A',*p,G.sample(*p)-.14,rr.uniform(8.,13.2))
  for r in [468,478,496]:
   instance('walker'+str(rr.randrange(8)),q*24.81,-r,-.086,1,90,'street/人物',t)


def square():
 u,v=pix(*axis(0,231.52))
 code='G-04'
 catalog(code,'润泽广场','gate',u,v,1.2,82.7,82.3,3.2,45,1,'A','植草方格、十字步道与中间置石，边界按航拍图像拟合。')
 with Mesh('润泽广场 · 广场台基与花圃','gate',t,code=code) as m:
  m.box(0,-232.18,-.98,83.01,75.81,2.119,'Granite')
  m.box(0,-232.18,1.138,83.01,75.81,.066,'Paver')
  for s in (-1,1):
   for j in (-1,1):
    shape=Polygon(rect(s*18.54,-232.74+j*16.23,30.07,27.4))
    q=shape.difference(Point(0,-232.74).buffer(15.55,quad_segs=24))
    m.prism(list(q.exterior.coords),1.196,.083,'StoneBorder','Grass')
    points=list(q.exterior.coords)
    m.line([(*p,1.26)for p in points],.173,.16,'Edge')
    for u in range(21):
     x=s*rr.uniform(3.94,32.9);y=j*rr.uniform(3.11,29.63)
     if x**2+y**2>269:instance('meadow',x,y-232.74,1.24,rr.uniform(.36,.71),parent=t)
  m.arc(0,-232.74,1.203,14.87,15.57,0,360,.022,'Sand',68)
  m.box(0,-232.74,1.203,12.1,9.4,.23,'Portal')
  m.box(0,-232.74,1.427,11.76,9.06,.056,'Grass')
  # Split limestone with narrow vertical solution fissures and planted pockets.
  import parvis;parvis.limestone(m,t)
  for q in [-1,1]:
   for k in range(6):
    x=q*37.82;y=-202.21-k*11.94
    instance('bollard',x,y,1.21,1,0,'street/广场灯',t)
    if k%2==0:lamp('广场灯',x,y,2.1,21,r=.23,parent=t)
   for r in [203,226,253,266]:
    instance('bench',q*39.83,-r,1.209,1.21,90,'street/座椅',t)
    instance('bin',q*39.82,-r-1.67,1.21,1,90,'street/垃圾桶',t)
   for j in range(8):
    x=q*rr.uniform(44.82,48.37);r=204+j*9.51
    X,Y=axis(x,r)
    h=G.sample(X,Y)
    instance('tree_A' if j%2 else 'tree_B',X,Y,h-.21,rr.uniform(8.5,12.46))
    for l in range(6):
     u,v=axis(x+rr.uniform(-2,2),r+l*1.74)
     instance('shrubB',u,v,G.sample(u,v),rr.uniform(.54,1.41))
  for k in range(9):
   y=-270.31-k*.459-(2.643 if k>4 else 0);z=1.204-k*.14975
   m.box(0,y,-.874,83.18,.479,z+.874,'Granite')
   m.box(0,y-.016,z-.053,83.22,.461,.057,'Paver')
   m.box(0,y-.247,z-.069,83.22,.057,.073,'StoneBorder')
   # Mitred joints and the contrasting chamfer on individual granite steps.
   m.box(0,y-.241,z-.042,83.226,.068,.046,'Concrete')
   for j in range(52):
    x=-41.17+.824*(k%2)+j*1.59
    m.box(x,y-.279,z-.148,.013,.019,.152,'StoneBorder')
    m.box(x,y-.042,z+.003,.013,.447,.002,'StoneBorder')
  m.box(0,-273.682,-.741,83.18,2.734,1.345,'Paver')
  blocker('G-04',0,-232.18,-.36,83.01,75.81,1.564,parent=t)
  # Profile for a simple traversable stair proxy
  for j in range(9):blocker('G-04',0,-270.31-j*.459-(2.643 if j>4 else 0),-.875,83.12,.461,2.079-j*.14975,parent=t)
  blocker('G-04',0,-273.682,-.741,83.12,2.734,1.345,parent=t)
  for j,(x,r) in enumerate([(-36.6,252),(38.4,208),(37.1,206),(-4,218),(-5,221),(27,267)]):
   instance('walker'+str(j%8),x,-r,1.218,rr.uniform(.94,1.03),rr.choice([55,0,180]),'street/人物',t)
  for i,x,r,a,sz in [(8,21.59,269.68,0,1.039),(9,24.37,266.84,164,1.018),(4,25.59,266.61,162,.983),(0,33.55,260.71,149,.949)]:
   instance('walker'+str(i),x,-r,1.205,sz,a,'street/人物',t)
  # Fluted white lamppost with turned collar, curved arm and ellipsoidal head.
  for s in (-1,1):
   x=28.711*s; y=-280.187; z=-.146
   for dz,r,r2,h in [(0,.142,.125,.103),(.1,.126,.092,.593),(.69,.101,.098,.129),(.817,.088,.081,.093),(.91,.075,.069,.143),(1.04,.082,.071,.099),(1.12,.065,.053,3.924),(5.02,.067,.05,.246)]:
    m.pillar(x,y,z+dz,r,h,'Snow',16,r2)
   for dz in [.125,.69,.74,.805,.93,1.04,1.096,5.03]:
    m.pillar(x,y,z+dz,.11 if dz<.92 else .08,.027,'Cap',16)
   for i in range(7):
    p=lambda j:(x+s*j*j*.005,y-.017*j,z+5.23+.084*j)
    m.rod(p(i),p(i+1),.036,'Snow',9,caps=True)
   m.orb(x+.274*s,y-.176,z+5.864,.162,.302,.089,'Alu',18,8)
   m.orb(x+.274*s,y-.191,z+5.828,.146,.271,.067,'Lantern',18,8)
   lamp('广场 · 台阶灯',x+.274*s,y-.19,z+5.57,193,(1.,.752,.48),.29,(0,0,-1),1.6,t)
def flag(m,x,y,z,w,d,color,china=False):
 def p(u,v,extra=0):
  return x-u*w,y+.32*sin(8*u+v*.63)*u+.04*u+extra,z-v*d-.24*u*u+.056*sin(12*u)*u
 for j in range(30):
  for k in range(10):
   m.face(color,p(j/30,k/10),p((j+1)/30,k/10),p((j+1)/30,(k+1)/10),p(j/30,(k+1)/10))
 if china:
  for tx,ty,r,a in [(5,5,3,90),(10,2,1,211),(12,4,1,188),(12,7,1,164),(10,9,1,141)]:
   for j in range(10):
    def q(i):
     dx,dy=pol(r*(.382 if i%2 else 1),a+36*i)
     return p((tx+dx)/30,(ty-dy)/20,-.016)
    m.face('PetalGold',p(tx/30,ty/20,-.016),q(j),q(j+1))
 else:
  for j in range(24):
   def q(i,r):
    dx,dy=pol(r,15*i);return p(.5+dx,.5+dy*1.5,-.018)
   m.face('Ink',q(j,.194),q(j+1,.194),q(j+1,.146),q(j,.146))
def median():
 with Mesh('南门 · 三旗台与中央绿带','gate',t) as m:
  import parvis
  parvis.build()
  for r,d in [(347.06,84.19),(424.38,48.62)]:
   lawn(m,0,-r,24.87,d,6.23,-.293)
   for x in [-1,1]:
    for k in range(11 if r<360 else 7):
     y=-r+d*.5-7.29-6.75*k
     u=x*10.57
     p,q=platepos(u,y)
     instance('topiary',u,y,-.247,(1.93,1.91,1.43),parent=t)
     if k%2==0:
      instance('tree_B' if k==2 else 'garden',p,q,-.27,rr.uniform(5.62,6.64))
     for j in range(6):
      if abs(y-j+r)<26:instance('shrubC',x*11.39,y-j,-.226,rr.uniform(.68,1.15),parent=t)
    for j in range(15 if r<360 else 8):instance('salvia',x*10.33,-r+d*.5-5.23-j*5.31,-.19,rr.uniform(.7,1.06),parent=t)
  m.box(0,-297.48,-.239,12,7,.38,'Granite')
  for j in range(4):m.box(0,-297.48,.139+j*.132,11.4-j*.68,6.88-j*.72,.135,'Paver')
  for q in [-1,0,1]:
   h=15.34 if not q else 14.43
   x=q*3.34
   m.pillar(x,-297.48,.651,.124,h,'Silver',18,.065)
   m.pillar(x,-297.48,.61,.23,.6,'Lime',14,.19)
   m.orb(x,-297.48,h+.71,.115,.115,.129,'Gilt',10,7)
   if not q:flag(m,x,-297.48,h+.59,3.11,2.07,'Flag',True)  # Side flags are detailed in homecoming.py.
   lamp('旗台洗光',x,-298.98,.84,34,r=.51,parent=t)
 for s in [-1,1]:
  for j in range(17):
   r=296+j*9.15
   if abs(r-394)<9.1:continue
   x,y=axis(s*28.01,r)
   z=G.sample(x,y)-.113
   instance('tree_A' if j%3==0 else 'avenue'+str(j%3),x,y,z,rr.uniform(8.51,12.11))
   for k in range(9):
    p=axis(s*25.8,r+k*.98)
    instance('shrubB',*p,G.sample(*p)-.12,rr.uniform(.84,1.12))
   if j%3==0:instance('bin',*axis(s*24.6,r+2),z+.21,1,45,'street/垃圾桶')
def build():
 square();median();gatehouses();inscription()
 log('main gate')

