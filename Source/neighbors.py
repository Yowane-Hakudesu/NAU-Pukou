"""Small outdoor vignettes based on the October and September snapshots.
The dorm window and lotus bank are narrative placements, without room numbers.
"""
from geom import *
from terrain import G
from scipy.interpolate import PchipInterpolator
from math import tau
from scipy.spatial.transform import Rotation
r=random.Random(622481)
U=r.uniform;C=r.choice
def loz(m,rows,ma,n=28,sub=2,axis='z',tr=(0,0,0,0)):
 if getattr(m,'sdf',None):return m.sdf.part(rows,axis)
 # Smooth elliptical sections, key rings in (z, x, y, rx, ry) or (x, y, z, ry, rz).
 a=PchipInterpolator(np.arange(len(rows)),rows,axis=0)(np.linspace(0,len(rows)-1,(len(rows)-1)*sub+1))
 off=len(m.v)
 for j,(q,x,y,b,c) in enumerate(a):
  for k in range(n):
   X=x+b*cos(k*tau/n);Y=y+c*sin(k*tau/n)
   X,Y,Z=(X,Y,q) if axis=='z' else (q,X,Y)
   m.v.append((*at(tr[0],tr[1],tr[3],X,Y),Z+tr[2]))
  if j>0:
   for k in range(n):
    i=off+(j-1)*n+k;l=off+(j-1)*n+(k+1)%n
    m.idx(ma,i,l,l+n,i+n)
 for y,rev in ((off,True),(off+n*(len(a)-1),False)):
  m.idx(ma,*list(range(y,y+n))[::-1 if rev else 1])
def window():
 from residence import RUN
 u,v,w,th=RUN[9]
 L=w*.474-2.59
 step=(L-.82)/round((L-.8)/3.678)
 x=w*.5-L*.5+step
 t=(*at(*pos(u,v),th,x,-8.167),3.09,th)
 with Mesh('晚归 · 窗框与窗台','dorm/润园',t,.003,code='D-R10') as m:
  m.box(.0,.254,.56,3.427,.75,.18,'College')
  m.box(0,.268,-.127,3.428,.708,.703,'Concrete')
  for k in range(3):m.box(0,-.095,.221*k,3.436,.023,.006,'StoneBorder')
  m.box(0,.232,2.602,3.447,.8,.34,'IvoryGable')
  m.box(0,.134,2.624,3.481,.681,.147,'Cap')
  m.box(0,.642,.742,3.359,.051,1.894,'Interior')
  for s in (-1,1):
   m.box(s*1.659,.337,.025,.173,.707,2.612,'Lime')
   m.box(s*1.58,.281,.709,.086,.622,1.886,'Silver')
  for q in range(5):
   a=-1.559+q*.7795
   m.box(a,-.04,.721,.048,.072,1.893,'Zinc')
   if q<4:
    for z,h in [(.73,1.534),(2.286,.273)]:
     m.face('ClearStudy',(a+.019,-.031,z),(a+.76,-.031,z),(a+.76,-.031,z+h),(a+.019,-.031,z+h))
  for z in [.729,2.244,2.562]:m.box(0,-.049,z,3.137,.073,.042,'Zinc')
  for z in (.864,.983,1.102):
   m.box(0,-.101,z,3.222,.037,.036,'Zinc')
  for s in (-1,1):m.box(s*.834,-.055,.743,.036,.144,.389,'Zinc')
  m.box(-.337,-.083,1.123,2.419,.045,.039,'Zinc')
  for i in range(68):
   x1=-1.59+i*.0464;x2=x1+.0464
   y1=.488+.053*sin(i*.895);y2=.488+.053*sin((i+1)*.895)
   if x2<-.732 or x1>.827 or .193<x1<.28:
    m.face('Drape',(x1,y1,.761),(x2,y2,.761),(x2,y2,2.594),(x1,y1,2.594))
  # An open shelf and a handful of plain files, without any personal information.
  m.box(.584,.362,.752,.865,.43,.09,'Auburn')
  q=.242
  for i in range(8):
   a=U(.033,.096);h=U(.511,.705)
   m.box(q+a*.5,.307,.847,a,.239,h,C(['Maple','Birch','ChairCream','BrownBox']))
   m.box(q+a*.5,.185,.961,a*.874,.008,.015,'Coffee')
   q+=a+.003
  m.pillar(-.99,.185,.746,.093,.18,'Frost',28,.079)
  m.pillar(-.99,.185,.926,.076,.034,'FernGreen',28)
  m.box(-1.147,.189,.751,.174,.185,.217,'ChairCream')
  for j in range(6):
   m.rod((-1.147,.19,.92),(-1.142+U(-.104,.104),.19+U(-.04,.04),U(1.083,1.266)),.008,C(['IvoryGable','Steel','FernGreen']),7)
  m.box(0,.29,2.532,1.53,.021,.021,'ColdLamp')
  lamp('宿舍 · 窗边台灯',-.312,.126,2.47,7.041,(1,.889,.669),.13,(.006,-.03,-1),.765,t)
  lamp('宿舍 · 路灯余光',-1.52,-2.566,3.177,47.,(.86,.92,1),.22,(.412,.851,-.471),1.32,t)
  m.box(.01,-.373,-.276,3.682,.637,.266,'MossPaver')
 with Mesh('窗边的小黄鸟','dorm/润园',t,smooth=True,code='D-R10') as m:
  p=(-.463,.195,.741,24.)
  loz(m,[(0,0,0,.147,.134),(.032,.003,0,.189,.151),(.168,.022,0,.225,.167),(.312,.019,0,.216,.168),(.422,.014,0,.186,.155),(.578,.002,0,.13,.128),(.696,-.033,0,.128,.122),(.759,-.036,0,.107,.099),(.798,-.048,0,.072,.064),(.817,-.049,0,.026,.022),(.819,-.05,0,.003,.003)],'Chick',36,3,tr=p)
  def blob(x,y,z,dx,dy,dz,col,n=20):
   xx,yy=at(*p[:2],p[3],x,y);m.orb(xx,yy,z+p[2],dx,dy,dz,col,n,14)
  for s in (-1,1):
   blob(-.102,.092*s,.732,.041,.028,.036,'ToyTeal')
   blob(-.117,.105*s,.734,.0245,.022,.024,'BirdEye')
   blob(-.13,.123*s,.741,.0042,.0042,.0043,'PearlCloth',12)
   blob(.037,.132*s,.268,.107,.04,.147,'ChickWing')
  blob(-.155,0,.664,.026,.045,.014,'Beak')
  blob(-.151,.001,.649,.03,.043,.011,'Orange')
  blob(-.161,.001,.656,.021,.041,.002,'Coffee')


catUV=1507.848,983.765
catZ=2.423
catA=-68.41
def cat():
 # Body axis through the haunches and ribs. Staggered paws rest on one stone.
 t=(*pos(*catUV),catZ,catA)
 ma='CatFur'
 lamp('廉园 · 林间漫射',.716,-1.371,2.013,34.,(1.,.914,.793),.16,(-.45,.63,-1.),2.94,t)
 with Mesh('荷塘边 · 小白猫','street/水岸日常',t,smooth=True) as m:
  m.sdf=FurShell()
  loz(m,[(-.228,.003,.22,.005,.019),(-.208,.002,.213,.039,.056),(-.164,.002,.209,.062,.089),(-.115,0,.207,.068,.088),(-.075,-.004,.199,.061,.082),(-.006,0,.196,.063,.074),(.063,.004,.208,.069,.076),(.106,.004,.213,.065,.079),(.136,.014,.215,.055,.061),(.175,.022,.23,.046,.044),(.211,.03,.223,.042,.044),(.223,.032,.213,.028,.021)],ma,36,3,'x')
  # Tail curves back and away from the near hind leg.
  loz(m,[(-.408,-.014,.057,.002,.002),(-.395,-.013,.058,.014,.014),(-.354,-.011,.071,.017,.019),(-.319,-.004,.092,.018,.024),(-.285,.008,.119,.018,.025),(-.253,.018,.164,.018,.029),(-.224,.02,.214,.021,.033),(-.207,.019,.239,.021,.023),(-.179,.008,.245,.023,.022)],ma,21,3,'x')
  for s in (-1,1):
   a=-.133 if s<0 else -.256;b=-.048 if s<0 else .043
   loz(m,[(.016,a,b,.019,.016),(.045,a-.012,b,.017,.014),(.079,a-.034,b,.018,.014),(.094,a-.036,b,.019,.015),(.127,a-.012,b,.028,.021),(.16,-.147+.018*s*-1,b*.79,.049,.032),(.204,-.143+.012*s*-1,b*.76,.06,.033),(.24,-.146,.8*b,.051,.028),(.269,-.143,.81*b,.021,.017)],ma,23,3)
   a2=.091 if s<0 else .153;b2=-.035 if s<0 else .061
   loz(m,[(.014,a2,b2,.016,.014),(.044,a2-.008,b2,.014,.013),(.082,a2-.004,b2,.017,.016),(.14,a2-.011,b2,.025,.02),(.172,.078+.014*s,b2*.82,.041,.024),(.221,.087+.013*s,b2*.812,.047,.029),(.252,.081+.012*s,b2*.79,.033,.017),(.276,.086+.012*s,b2*.71,.014,.009)],ma,23,3)
   for x,y in [(a,b),(a2,b2)]:
    m.orb(x+.007,y,.015,.026,.018,.0158,ma,16,10)
    for q in range(3):m.orb(x+.026-.004*abs(q-1),y+.0094*(q-1),.0118,.011,.0077,.0121,ma,11,7)
  m.sdf.shell(m,ma);m.sdf=None
  # Head has a slight downward pitch and turns towards the lotus.
  split=len(m.v)
  m.orb(0,0,0,.058,.056,.054,ma,29,21)
  m.orb(.024,0,-.025,.04,.047,.032,ma,22,14)
  m.orb(.05,0,-.037,.023,.026,.017,ma,20,11)
  for s in (-1,1):
   m.orb(.057,s*.014,-.024,.019,.017,.016,ma,17,11)
   # Tapered ear cup and fold into the skull
   rr=[(-.028,s*.005,.034),(-.043,s*.042,.011),(-.016,s*.058,.008),(.009,s*.047,.019),(.006,s*.019,.039)]
   tip=(-.021,s*.062,.082)
   mid=(-.001,s*.041,.039)
   for j in [0,1,2,3,4]:
    p,q=rr[j],rr[(j+1)%5]
    if s<0:p,q=q,p
    if j==3:
     mix=lambda a,b,f:tuple(a[i]*(1-f)+b[i]*f for i in range(3))
     ia,ib,it=[mix(x,mid,.26) for x in (p,q,tip)]
     m.face(ma,p,q,ib,ia);m.face(ma,q,tip,it,ib);m.face(ma,tip,p,ia,it)
     m.face('EarPink',ia,ib,it)
    else:m.face(ma,p,q,tip)
   m.orb(.048,s*.027,.001,.0095,.012,.0094,'BirdEye',18,10)
   m.orb(.051,s*.028,.001,.00911,.011,.0092,'CatIris',18,10)
   m.orb(.055,s*.03,.001,.0066,.0048,.0082,'BirdEye',17,11)
   m.orb(.06,s*.032,.004,.0014,.0014,.0015,'Whisker',8,6)
   for j in range(7):
    p=(.058+.004*cos(j*.91),s*.025,-.027+.0013*j)
    q=(.06+U(-.006,.011),s*U(.047,.054),-.023+U(-.007,.006))
    e=(q[0]+U(-.018,.009),s*U(.075,.104),q[2]-.003+U(-.013,.012))
    m.rod(p,q,.00036,'Whisker',4,.00023);m.rod(q,e,.00023,'Whisker',4,.000054)
  m.orb(.0745,.0,-.0194,.006,.0114,.0061,'EarPink',15,10)
  a=Rotation.from_euler('xyz',[-3.,29.,11.2],degrees=True)
  m.v[split:]=(a.apply(np.array(m.v[split:]))+np.array([.225,.037,.216])).tolist()
  # Thin silhouette hairs only on the body, never on the eyes and nose.
  fv=np.array(m.v);idx=np.cumsum(m.c)-m.c
  ids=np.asarray(m.ind)
  faces=ids[idx[(np.array(m.c)==4)&(np.array(m.m)==m.mats[ma]),None]+np.arange(4)]
  vv=fv[faces]
  N=np.cross(vv[:,1]-vv[:,0],vv[:,3]-vv[:,0])
  A=np.linalg.norm(N,axis=1);N/=np.maximum(A[:,None],1.e-7)
  rng=np.random.default_rng(1748)
  sel=rng.choice(len(A),10239,p=A/A.sum())
  q=vv[sel];n=N[sel];f=rng.uniform(0,1,(2,len(sel),1))
  pp0=q[:,0]*(1-f[0])+q[:,1]*f[0];pp1=q[:,3]*(1-f[0])+q[:,2]*f[0]
  base=pp0*(1-f[1])+pp1*f[1]-n*.00029
  side=np.cross(n,[0,0,1])*.000371
  hairs=base+n*rng.uniform(.0012,.0047,(len(sel),1))+np.array([-.00131,0,-.00127])+rng.normal(0,.00078,base.shape)
  start=len(m.v);m.v.extend(np.stack((base-side,base+side,hairs),axis=1).reshape(-1,3).tolist())
  for k in range(start,len(m.v),3):m.idx(ma,k,k+1,k+2)
def bank():
 t=(*pos(*catUV),catZ,catA)
 def local(x,y):return at(*t[:2],catA,x,y)
 def z0(x,y):return G.sample(*local(x,y))-catZ
 for (key,group),items in instances.items():
  if group.startswith('plants'):
   def keep(item):
    x,y=rot(item[0]-t[0],item[1]-t[1],-catA)
    return not(-1.18<x<2.04 and -2.62<y<.381)
   items[:]=[p for p in items if keep(p)]
 with Mesh('廉园 · 水边的石坎','water',t,.009) as m:
  m.box(-.844,.019,-.833,2.391,.528,.833,'Concrete')
  m.box(-.833,-.012,-.772,2.406,.551,.637,'MusicStone')
  m.box(-1.014,.061,-.642,2.788,.643,.241,'InkMarble')
  blocker('LOTUS',-.844,.019,-.833,2.391,.528,.833,parent=t)
  for k in range(51):
   x=U(-2.032,.321);y=U(-.195,.244)
   if -.46<x<.318 and abs(y)<.129:continue
   m.orb(x,y,.001,U(.002,.013),U(.004,.014),U(.0007,.005),C(['Twig','Earth','Soil','Coffee']),7,5,.34)
  for j in range(21):
   x=-1.88+j*.207
   y=-1.833+.098*x;z=max(.014,z0(x,y)+.03)
   m.box(x,y,z-.18,.209,.191,.18,'Granite',5.6)
   for k in range(8):
    m.box(x-.049*(k%2),y-.166-k*.102,z-.157,.204,.099,.145,C(['CityRed','CityRed','CityClay','CityRed','Terracotta']),5.6)
  for i in range(37):
   x=U(-2.2,2.32);y=U(-1.63,-.329)
   z=z0(x,y)+.016;ma=C(['Wood','Soil','Earth','GrassDry','BrownBox','Bench'])
   a=U(0,360);h=U(.02,.083);w=h*.419
   m.face(ma,(x,y,z),(*at(x,y,a,h*.42,-w),z+.006),(*at(x,y,a,h,.0),z+.017),(*at(x,y,a,.58*h,w),z+.003))
 for j in range(268):
  x=U(-2.512,2.352);y=U(-1.68,.847)
  if -2.139<x<.389 and -.321<y<.344:continue
  z=z0(x,y)
  if z<- .531:continue
  kind='rush' if y>.338 else 'meadow' if j%3 else 'shortgrass'
  instance(kind,x,y,z-.028,U(.313,.72) if kind=='rush' else U(.4,1.22),U(0,360),'plants/廉园莲池',t)
 for j in range(55):
  x=U(-2.,1.97);y=U(.847,2.09)
  if z0(x,y)>-.616:continue
  instance(C(['lotus2','lotus1','lotus2']),x,y,1.91-catZ,U(.928,1.494),U(-180,180),'plants/廉园莲池',t)
 for x,y in [(1.1,1.71),(-.842,1.241),(.745,2.12)]:instance('lotusPink',x,y,1.91-catZ,1.261,U(0,360),'plants/廉园莲池',t)
 cat()


class FurShell:
 """A small surface net for continuous joints between the loft sections."""
 def __init__(self):
  self.ds=.00362
  self.origin=np.array([-.45,-.14,-.03])
  self.shape=(219,80,105)
  self.field=np.full(self.shape,.07,dtype=np.float32)
  self.coords=[self.origin[k]+self.ds*np.arange(n) for k,n in enumerate(self.shape)]
 def part(self,rows,axis):
  rows=np.asarray(rows)
  # Densify each interval without overshooting the curve at the hocks.
  a=PchipInterpolator(np.arange(len(rows)),rows,axis=0)(np.linspace(0,len(rows)-1,(len(rows)-1)*8+1))
  k=0 if axis=='x' else 2;i=(k+1)%3;j=(k+2)%3
  def select(q,lo,hi):
   return slice(max(0,int((lo-.015-self.origin[q])/self.ds)),min(len(self.coords[q]),int((hi+.016-self.origin[q])/self.ds)+1))
  ranges=[slice(None)]*3
  ranges[k]=select(k,a[0,0],a[-1,0]);ranges[i]=select(i,(a[:,1]-a[:,3]).min(),(a[:,1]+a[:,3]).max());ranges[j]=select(j,(a[:,2]-a[:,4]).min(),(a[:,2]+a[:,4]).max())
  def vec(k):return self.coords[k][ranges[k]].reshape([1 if q!=k else -1 for q in range(3)])
  z,x,y=vec(k),vec(i),vec(j)
  cx,cy,rx,ry=[np.interp(z,a[:,0],a[:,o]) for o in [1,2,3,4]]
  sdf=(np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2)-1)*np.minimum(rx,ry)
  boundary=np.maximum(a[0,0]-z,z-a[-1,0])
  sdf=np.maximum(sdf,boundary)
  cur=self.field[tuple(ranges)]
  f=.012
  cur[:]=np.minimum(sdf,cur)-np.maximum(f-np.abs(sdf-cur),0)**2/(4*f)
 def shell(self,m,ma):
  F=self.field;allquads=[];positions=[]
  for k in range(3):
   i=(k+1)%3;j=(k+2)%3
   s=np.array(np.nonzero(np.diff(F<0,axis=k))).T;e=s.copy();e[:,k]+=1
   t0=F[tuple(s.T)];t1=F[tuple(e.T)]
   xyz=s.astype('d');xyz[:,k]+=t0/(t0-t1)
   corners=np.repeat(s[:,None,:],4,axis=1)
   corners[:,:,i]-=np.array([1,0,0,1]);corners[:,:,j]-=np.array([1,1,0,0])
   corners[t0>0]=corners[t0>0,::-1]
   allquads.append(np.ravel_multi_index(tuple(np.moveaxis(corners,-1,0)),self.shape));positions.append(xyz)
  keys,inv=np.unique(np.concatenate(allquads).ravel(),return_inverse=True)
  quads=inv.reshape(-1,4)
  xyz=np.repeat(np.concatenate(positions),4,axis=0)
  verts=np.stack([np.bincount(inv,v) for v in xyz.T],1)/np.bincount(inv)[:,None]
  nxt=np.roll(quads,1,axis=1).ravel();counts=np.bincount(inv)
  for j in range(6):
   avg=np.stack([np.bincount(inv,v) for v in verts[nxt].T],1)/counts[:,None]
   verts+=.443*(avg-verts)
  shift=len(m.v)
  m.v.extend((verts*self.ds+self.origin).tolist())
  for face in (quads+shift).tolist():m.idx(ma,*face)

