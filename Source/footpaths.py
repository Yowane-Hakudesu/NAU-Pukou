"""Detailed walking sections. The reference photos establish surfaces and
character. These paths are not claimed to be the original camera locations."""
from terrain import *
R=random.Random(52377)
U=R.uniform;C=R.choice
def fixtures():
 # Rounded extension arm and spine with leaf-shaped LED head.
 with Mesh('nauPole','proto',bevel=.004) as m:
  for z,r,h,r2 in [(-.22,.126,.45,.112),(.227,.109,.511,.093),(.731,.09,5.112,.067),(5.841,.059,1.422,.041)]:
   m.pillar(0,0,z,r,h,'Railing',19,r2)
  for z,r in [(.19,.139),(.26,.114),(.73,.097),(.807,.096),(5.923,.114),(6.21,.1),(6.87,.068)]:m.pillar(0,0,z,r,.043,'IvoryGable',16)
  a=[(-.017,0,5.73),(-.19,0,5.818),(-.294,0,5.949),(-.338,0,6.099),(-.294,0,6.28),(-.168,0,6.431),(.006,0,6.492),(.44,0,6.669),(.951,0,6.883),(1.694,0,7.196)]
  for p,q in zip(a,a[1:]):m.rod(p,q,.038,'Railing',10,caps=True)
  m.rod((.023,0,6.11),(1.025,0,6.906),.029,'Railing',10)
  m.orb(1.68,0,7.178,.441,.138,.096,'Railing',21,8)
  m.orb(1.74,0,7.132,.391,.123,.067,'ColdLamp',18,7)
  for s in (-1,1):
   for i in range(7):
    m.box(1.482+i*.067,s*.043,7.041,.051,.034,.034,'ColdLamp')
 with Mesh('walkPole','proto',smooth=True) as m:
  for z,r,h,t,ma in [(-.126,.151,.281,.137,'Zinc'),(.153,.121,.446,.097,'Zinc'),(.584,.123,.081,.121,'Bronze'),(.661,.104,.052,.078,'Zinc'),(.698,.059,2.628,.044,'Zinc'),(3.32,.101,.096,.167,'Steel'),(3.413,.17,.37,.311,'Frost'),(3.777,.334,.026,.339,'Steel'),(3.803,.337,.079,.044,'Zinc')]:
   m.pillar(0,0,z,r,h,ma,24,t)
  m.orb(0,0,3.61,.088,.088,.116,'Lantern',14,8)
  for j in range(4):m.rod((*pol(.162,j*90),3.399),(*pol(.31,j*90),3.784),.011,'Steel',7)
 with Mesh('cover','proto') as m:
  for j,(d,ma) in enumerate([(.371,'Nickel'),(.341,'Tyre'),(.333,'Zinc'),(.319,'Steel'),(.304,'Zinc')]):
   m.pillar(0,0,-.019,d,.021+.0007*j,ma,38)
  for j in range(-5,6):
   a=j*.048;span=sqrt(.289**2-a*a)
   for i in range(-int(span/.05),int(span/.05)+1):
    if abs(i)<=1 and abs(j)<=1:continue
    m.tile(i*.05,a,.0053,.032,.012,'Steel',45 if i%2 else -45)
  m.box(0,0,.0045,.177,.081,.003,'Steel')
  for s in (-1,1):m.box(.243*s,0,.0047,.027,.038,.002,'Tyre')
 for k in range(4):
  with Mesh('litter'+str(k),'proto') as m:
   ma=['LeafFall','FallenGold','Earth','Twig'][k]
   m.rod((-.038,0,.0009),(.038,0,.0061),.00063,'Twig',3)
   for s in (-1,1):
    a=(.014,s*.024,.006);b=(.052,0,.013)
    m.face(ma,(-.021,0,.001),(.012,0,.004),a)
    m.face(ma,(.012,0,.004),b,a)
 # White poster and coloured ribbon. No name or portrait from the photograph is used.
 with Mesh('lampBanner','proto') as m:
  for z in (3.24,4.779):m.box(0,0,z,.877,.088,.032,'Nickel')
  m.box(.229,0,3.237,.422,.156,1.554,'Claret')
  m.box(-.196,0,3.237,.432,.16,1.554,'PearlCloth')
  for s in (-1,1):
   m.rod((-.191,s*.063,4.383),(-.191,s*.088,4.383),.154,'Claret',18,caps=True)
   m.rod((-.191,s*.088,4.383),(-.191,s*.096,4.383),.132,'Snow',18,caps=True)
   for x in [-.26,-.16]:m.box(x,s*.089,4.304,.033,.011,.137,'Claret')
   for j in range(5):
    y=.317 if j<3 else .217
    m.box(-.196,s*.086,3.553+.096*j,y,.015,.016,'Screen')
   for j in range(6):m.box(.271,s*.088,3.543+.141*j,.071,.011,.066,'ChairCream',11*j)
def grade():
 prepare_edge()
 G.clear(*pos(1176.64,1111.9),12.3,72.2,3)
 G.clear(*pos(1001.99,1093.4),15.34,54.76,-1.2)
 # The planted strip along the road stays clear of the T-junction.
 G.clear(*pos(1105,1062),148.39,18.76)
def point(road,i,x=0):
 return road['p'][i]+road['normal'][i]*x
def direction(road,i):
 n=road['normal'][i]
 return degrees(atan2(-n[0],n[1]))
def lamp1(road,i,x,name,power,poster=False,cool=False,k=.94):
 q=point(road,i,x);z=G.sample(*q)+.021
 angle=direction(road,i)+(90 if x<0 else -90)
 kind='walkPole' if name=='步道灯' else 'nauPole'
 group='street/林荫步道'
 instance(kind,*q,z,k,angle,group)
 d=0. if kind=='walkPole' else 1.68
 h=3.61 if kind=='walkPole' else 7.06
 v=at(*q,angle,d*k,0)
 lamp(name,*v,z+h*k,power,(.924,.958,1.) if cool else (1,.906,.701),.223,(0,0,-1),.593)
 if poster:instance('lampBanner',*q,z,k,angle+180,group)
def sweep(road,i0,i1,c,d,e,material,m):
 # Face on the path, measured in station intervals. d is the lateral centre.
 P=road['p'];N=road['normal']
 for j in range(i0,min(i1,len(P)-1)):
  def pt(i,s):
   q=P[i]+N[i]*s
   return (*q,G.sample(*q)+e)
  m.face(material,pt(j,d-c/2),pt(j+1,d-c/2),pt(j+1,d+c/2),pt(j,d+c/2))
def here(road,i,x,g=0):
 q=point(road,i,x)
 return (*q,G.sample(*q)+road['dh']+g)
def staff(road,i,x,k,s=1.,a=0.):
 instance('walker'+str(k),*here(road,i,x,.008),s,direction(road,i)+a,'street/人物')
def leaf(road,i,x,dy,sz=.9):
 v=here(road,i,x)
 q=at(*v[:2],direction(road,i),dy,0)
 z=G.sample(*q)
 instance('litter'+str(R.randrange(4)),*q,z+road['dh']+.007,sz,U(-180,180),'street/落叶')
def paving(m,road,i0,i1,width):
 # Individual stone sections, shallow cover and a band across the paving.
 P=road['p'];N=road['normal'];dh=road['dh']
 for j in range(i0,i1):
  ang=direction(road,j);q=P[j]
  if j%4==2:
   m.tile(*here(road,j,.0,.0031),.111,width-.02,'StoneBorder',ang)
   m.tile(*here(road,j,.0,.0041),.084,width-.043,'Edge',ang)
  if j%5==2:
   X,Y,Z=here(road,j,width*.5-.187,.007)
   m.box(X,Y,Z-.036,.726,.312,.036,'Steel',ang)
   for n in range(9):
    m.tile(*at(X,Y,ang,(n-4)*.077,0),Z+.001,.028,.217,'Seal',ang)
def passage(m,road):
 # West side of Jingxiu. A high hedge and willow canopy edge the lake.
 dh=road['dh'];w=road['w']*.5
 for side in [-1,1]:
  for j in range(4,43):
   p=point(road,j,side*(w+.034));q=point(road,j+1,side*(w+.034))
   z0=G.sample(*p)+dh+.046;z1=G.sample(*q)+dh+.046
   for k in range(2):
    a=k*.5;b=a+.498
    m.beam((*((1-a)*p+a*q),(1-a)*z0+a*z1),(*((1-b)*p+b*q),(1-b)*z0+b*z1),.121,.124,'StoneBorder' if j%8==0 else 'Concrete')
  for i in range(6,44,6):
   q=point(road,i,side*(w+2.603))
   scale=U(8.37,12.77);azimuth=U(0,360)
   if side<0 and 41.2<q[1]<54.1:continue
   instance('willow' if side<0 else 'crown'+str(i//6%3),*q,G.sample(*q)-.144,scale,azimuth,'plants/竞秀湖畔')
  for j in range(10,43):
   for i in range(R.randint(1,9)):leaf(road,j,side*U(w*.623,w-.121),U(-.813,.819),U(.53,1.31))
 for j in range(7,43):
  q=point(road,j,-w-1.071);z=G.sample(*q)
  for k in [-.47,.389]:
   x,y=at(*q,direction(road,j),k,U(-.166,.087))
   h=U(1.681,2.184)
   variant=C(['shrubC','shrubB','shrubL']);azimuth=U(-180,180)
   if not 41.7<y<53.9:instance(variant,x,y,z-.069,(2.44,2.334,h*1.227),azimuth,'plants/竞秀湖畔')
   for r in range(3):
    X,Y=at(x,y,direction(road,j),U(-.71,.71),.754)
    instance('shortgrass',X,Y,G.sample(X,Y)-.036,U(.66,1.37),U(1,360),'plants/竞秀湖畔')
 for i in range(17):
  j=R.randint(11,37);leaf(road,j,U(-w+.26,w-.21),U(-.83,.83),U(.91,1.73))
 for i in [13,19,31,37,42]:instance('cover',*here(road,i,.177,.0044),1.,direction(road,i),'street/井盖')
 for i in (11,25,39):lamp1(road,i,-3.392,'湖边步道',319.,i==25,True,.87)
 instance('bin',*here(road,17,3.212,.038),1.019,direction(road,17)-80,'street/林荫步道')
 for i,x,k in [(17,-1.46,12),(29,.861,13),(30,1.772,2),(34,.41,5),(38,-.296,7)]:
  staff(road,i,x,k,U(.949,1.046),U(-9,6))
def allee(m,road):
 w=road['w']*.5
 paving(m,road,1,31,w*2)
 for i in [5,9,12,16,19,23,27,31]:
  q=point(road,i,w+U(.71,1.26));h=U(10.83,14.68)
  instance('crown'+str(i%3),*q,G.sample(*q)-.092,(h*.881,h*.929,h),U(0,360),'plants/图书馆后路')
  for j in range(13):
   p=pol(U(.376,1.08),U(0,360),*q)
   instance('shortgrass',*p,G.sample(*p)-.045,U(.48,.89),U(-180,180),'plants/图书馆后路')
 for j in range(3,33):
  for s in (-1,1):
   if s>0:
    for k in range(20):leaf(road,j,U(1.837,3.439),U(-.82,.82),U(.679,1.63))
   if s<0 and not j%2:
    q=point(road,j,-w-U(1.297,2.743))
    instance(C(['shrubB','shrubC','topiary']),*q,G.sample(*q)-.111,U(1.36,2.484),U(-180,180),'plants/图书馆后路')
   for k in range(2):leaf(road,j,s*U(.11,3.181),U(-.86,.85))
 for i in [6,18,28]:lamp1(road,i,w+.392,'步道灯',90.)
 for i in [8,20,26]:
  q=point(road,i,-w-.667)
  m.box(*q,G.sample(*q)-.161,1.312,.539,.631,'Granite',direction(road,i))
 instance('bin',*here(road,10,-w-.464,.007),1.,direction(road,10)+90,'street/林荫步道')
 staff(road,9,.904,5,.978,180);staff(road,9,-.056,0,1.013,178)


def night_street(m,road):
 # Across from the teaching courts, emphasis on cool practical lights in the rain.
 w=road['w']*.5
 for i in range(91,181,11):
  for s in [-1,1]:
   if (i,s) in [(91,1),(135,-1),(135,1),(179,-1),(179,1)]:continue
   j=i+(2 if s==1 else 0)
   lamp1(road,j,s*(w+1.06),'雨夜路灯',351.,False,True,.984)
 for j in range(93,178,4):
  if 129<j<138:continue
  for s in (-1,1):
   X,Y=point(road,j,s*(w+2.336))
   z=G.sample(X,Y)
   if z<.75:continue
   v=U(9.21,12.26)
   instance('crown'+str((j+int(s))%3),X,Y,z-.098,(v*.957,v,v),U(0,360),'plants/竞慧湖岸')
   for k in range(4):
    x,y=point(road,j+k,s*(w+U(2.324,3.113)))
    z=G.sample(x,y)
    if z>1.:instance('meadow',x,y,z-.03,U(.74,1.479),U(-180,180),'plants/竞慧湖岸')
 for i in [94,98,106,121,143,162,171]:
  instance('cover',*here(road,i,(-.394 if i%2 else .494)*w,.0031),1.08,direction(road,i),'street/井盖')
 for j in [104,114,136,155]:
  if j==136:continue
  import parking
  parking.roadside('car'+str([104,114,155].index(j)),*point(road,j,w-1.254),road['dh'],direction(road,j)+180.854,1.,'street/车辆')
 for i,x,k in [(103,-2.974,14),(104,-1.788,4),(113,-1.416,15),(129,-1.841,9),(141,-1.557,12),(143,-2.33,4),(154,-1.681,15),(151,-.427,5)]:
  staff(road,i,x,k,U(.914,1.048),U(-9,7) if (i%3 and i!=103) else 158.)
 # Short, variable asphalt repairs. The wet response is evaluated by shaders.py.
 for j in (95,97,98,101,103,108,132):
  a=U(-1.71,1.41);d=direction(road,j)
  X,Y=point(road,j,a)
  for k in range(17):
   x,y=at(X,Y,d,.116,U(-.03,.029))
   z=G.sample(X,Y)+road['dh']+.0091;zz=G.sample(x,y)+road['dh']+.0091
   m.beam((X,Y,z),(x,y,zz),U(.009,.027),.008,'TarPatch')
   X,Y=x,y
 for i in (95,101,116,137):
  for k in range(11):leaf(road,i,U(-w+.381,w-.321),U(-.932,1.081),U(.947,1.612))
def build():
 fixtures();edge()
 for road in G.roads:
  fn={'栈桥东侧步道':passage,'图书馆后路':allee,'竞慧路':night_street}.get(road['name'])
  if fn:
   with Mesh(road['name']+' · 细部','street/步道细部') as m:
    fn(m,road)


def edge_road():
 return next(r for r in G.roads if r['name']=='栈桥东侧步道')
def prepare_edge():
 r=edge_road()
 P=r['p'];N=r['normal']
 X,Y,k=G.cell(164.,-45.,20.,72.)
 x0=np.interp(Y,P[::-1,1],P[::-1,0]);v=X-x0
 w=ease((v+4.582)/1.096)*ease((7.5-v)/3.752)*ease((Y+109.)/8.)*ease((27.-Y)/8.)
 G.grid[k]+=w*(1.077-G.grid[k])
 G.clear(163.,-45.,12.,123.,3.)
 for d in [-4.81,-3.42,-2.91,-1.43,1.43,3.1,4.82]:
  G.morepoints.append((P+N*d)[48:129])
def edge():
 r=edge_road()
 with Mesh('竞秀 · 湖岸挡墙及压顶','water/竞秀湖岸') as m:
  for i in range(52,123):
   if 52<=i<=57:continue
   p=point(r,i,-3.19);q=point(r,i+1,-3.19)
   m.beam((*p,-.236),(*q,-.236),.343,2.684,'Shore')
   m.beam((*p,1.119),(*q,1.119),.403,.123,'StoneBorder')
   if i%3==2 and i not in [119,122]:
    instance('bollard',*p,1.177,.74,90,'water/竞秀岸灯')
    lamp('岸灯',*point(r,i,-3.419),1.672,13.9,(.71,.89,1.),.176)
 # Photo study only. This particular landing does not enter the general layout.
 with Mesh('夜湖 · 近岸平台（推定）','water/实拍推定 · 近岸平台',(155.12,-97.745,1.112,-7.)) as m:
  m.box(0,0,-.467,19.246,4.369,.414,'Concrete')
  m.box(0,0,-.058,19.24,4.366,.058,'Deck')
  for j in range(90):
   m.tile((j-44.5)*.212,0,.001,.007,4.28,'Twig')
  for x in np.linspace(-8.796,8.,6):
   for y in [-1.597,1.597]:
    m.pillar(x,y,-3.04,.196,2.579,'Concrete',16)
   m.box(x,0,-.641,.433,4.12,.194,'Steel')
  for p,q,n in [((-9.56,-2.13),(9.53,-2.13),9),((-9.56,2.13),(9.53,2.13),9),((-9.56,-2.13),(-9.56,2.13),2)]:
   m.beam((*p,-.081),(*q,-.081),.141,.187,'StoneBorder')
   m.beam((*p,-.218),(*q,-.218),.203,.062,'BridgeLine')
   m.rod((*p,1.085),(*q,1.085),.04,'Railing',12,caps=True)
   for z in np.linspace(.128,.955,7):m.rod((*p,z),(*q,z),.009,'Nickel',6)
   for x,y in np.linspace(p,q,n+1):
    if n==2 and abs(y)>2:continue
    m.box(x,y,.009,.11,.11,.061,'Nickel')
    m.box(x,y,.038,.069,.069,1.05,'Railing')
    m.box(x,y,1.001,.096,.096,.053,'Railing')

