"""Runyuan creek and the public lane. No private room interiors.
Walkable slabs follow a continuous, surveyed road rather than level prefabs.
"""
from kit import *
from bankplan import *
from amenities import tree,wayfinding,spot
from courtgate import park
import terrain2
def plan():
 return Geo('sup_stream',xyz([-157.,650.,4.797]),A)
def at(g,d,y,z=0.):
 p=xyz([road(y)+d,y,height(y)+z])
 return (p-g.anchor)@g.matrix.T/(M*M)
def materials():
 # Seamless fired brick with an alternating half-brick lap, bedding sand,
 # mended seams and local colour variation. Separate underfoot model because
 # the bank itself, not the displacement, supports the paving.
 size=512;n=8
 y,x=np.mgrid[:size,:size].astype('f')
 rng=np.random.default_rng(62)
 row=(y//32).astype(int)
 ax=x+np.where(row%2,32.,0.)
 col=(ax//64).astype(int)%n
 vc=np.minimum(63-ax%64,ax%64);hc=np.minimum(31-y%32,y%32)
 dst=np.minimum(vc,hc)
 grain=rng.normal(0,1,(size,size))
 cloud=cv2.resize(rng.normal(0,1,(48,48)),(size,size),interpolation=cv2.INTER_CUBIC)
 vein=cv2.resize(rng.normal(0,1,(152,152)),(size,size),interpolation=cv2.INTER_CUBIC)
 vary=rng.uniform(-1,1,(2*n,n))[row,col]
 color=(np.array([154.,103.,75.])+vary[...,None]*[21.,17.,14.]+(9*grain+3*cloud+6*vein)[...,None])
 mortar=(dst+.46*vein<.91)|(grain>2.79)
 color[mortar]=[73.,67.,54.]+(8*grain[mortar]+5*cloud[mortar])[:,None]
 color[(dst>=1.02)&(dst<1.85)]+=18.

 vtf(ASSET/'n2_footbrick',Image.fromarray(color.clip(22,237).astype('B')),False)
 vmt(ASSET/'n2_footbrick','UnlitGeneric',{'$basetexture':'nau/n2_footbrick','$model':1,'$surfaceprop':'brick','$nocull':1})
 # A muted green, slowly moving surface set below the stone walls. Do not
 # trigger a second campus reflection rendering pass for a shallow channel.
 vx,vy=np.meshgrid(np.linspace(0.,2*pi,512,endpoint=False),np.linspace(0.,2*pi,512,endpoint=False))
 wave=np.zeros_like(vx)
 for i in range(71):
  k=1+rng.random()*4.63
  wave+=np.sin(vx*round(rng.normal(0,k))+vy*round(rng.normal(0,k*4.83))+rng.uniform(0,6.281))/k
 wave/=wave.std()
 out=np.clip([55.,83.,66.]+wave[...,None]*[4.5,6.1,5.7]+np.maximum(0,wave-1.56)[...,None]**2*[46.,58.,59.],13,215)
 vtf(ASSET/'n2_rill',Image.fromarray(out.astype('B')),False)
 water=(ASSET/'ripple.vmt').read_text('ascii')
 water=water.replace('nau/ripple','nau/n2_rill').replace('"65"','"86"').replace('0.0075','0.0128')
 water=water.replace('    "Proxies"','    "$envmap" "nau/rz_cube"\n    "$envmaptint" "[.165 .179 .167]"\n    "Proxies"')
 (ASSET/'n2_rill.vmt').write_text(water,'ascii')
def cross(y):
 return next((c for c in CROSS if abs(c-y)<half(c)),0.)
def span(c,y):return c in FOOT or abs(c-y)<half(c)-WALK
def intervals():
 breaks=set([*BOUND,*[float(a)for a in Y if BOUND[0]<a<BOUND[1]]])
 for c in CROSS:
  for s in [-1.,1.]:
   breaks.add(c+s*half(c))
   if c in AVENUES:breaks.add(c+s*(half(c)-WALK))
 limits=sorted(breaks)
 for i,(a,b)in enumerate(zip(limits,limits[1:])):
  if b-a>.001:yield i,a,b
def channel(g):
 # Continuous bed, silt-coloured margins and stone retaining walls support
 # both banks. Abutments extend to the bed, with no forcefield over water.
 for j,y0,y1 in intervals():
  mid=(y0+y1)*.5
  c=cross(mid)
  uv0=(y0-BOUND[0])*.625
  uv1=(y1-BOUND[0])*.625
  def face(a,b,z,w=None):
   if w is None:w=z
   return np.array([at(g,a,y0,z),at(g,b,y0,w),at(g,b,y1,w),at(g,a,y1,z)])
  def tile(a,b,z,w,k,deep=.283,solid='base'):
   v=face(a,b,z,w)
   q=np.vstack([v-[0,0,deep],v])
   if max(z,w)<-.115:g.block(q,k,solid)
   else:
    from banklight import coords
    g.add(q[TRI[np.r_[0,1,4:12]]],k)
    g.hull(q,solid)
    uv,mat=coords(a,b,y0,y1)
    g.exact(T4(v),T4(uv),mat)
  a=WATER_A;b=WATER_B
  # A flared apron over the lip where the mesh joins the ground.
  tile(28.017,29.453,.081 if c else .069,-.051,'Portal'if c else'Road',.283)
  t=face(a-.035,b+.035,-.718)
  uv=np.array([[0,uv0/5.63],[1,uv0/5.63],[1,uv1/5.63],[0,uv1/5.63]])
  g.exact(T4(t),T4(uv),'n2_rill')
  tile(a-.075,b+.075,-1.077,-1.077,'MossPaver',.463)
  for s,x in [(-1,a),(1,b)]:
   d=x+s*.411
   tile(min(x,d),max(x,d),-.116,-.116,'StoneBorder',1.217)
  if c:
   # A flat single-span bridge and two raised sidewalks. Main load-bearing
   # slab and the column masses remain outside the free channel.
   tile(LM-.403,28.017,.081,.081,'Portal',.304)
   if not span(c,mid):
    tile(LM-.043,28.006,.222,.222,'Lime',.141)
   for x in [a-1.47,b+.972]:
    tile(x-.631,x+.631,-.223,-.223,'StoneBorder',1.071)
  else:
   tile(LM-.341,LM+.051,.164,.164,'Portal')
   tile(LM+.051,6.618,.127,.127,'Soil',.374)
   tile(6.618,10.252,.151,.151,'Granite',.419)
   tile(10.252,10.493,.151,.151,'Portal',.457)
   tile(10.493,a-.432,.116,-.103,'MossPaver',.483)
   tile(a-.432,a,.017,.017,'Granite',.171)
   tile(b,b+.456,.071,.071,'Portal',.239)
   tile(b+.456,23.148,-.092,.071,'MossPaver',.456)
   tile(23.148,23.359,.114,.114,'Granite',.491)
   tile(23.359,28.017,.069,.069,'Road',.417)
   # A few earth-tone joints below the stone coping.
   for s,x in [(-1,a),(1,b)]:
    u=x-s*.015
    v=face(min(x,u),max(x,u),-.457)
    g.add(T4(v),'Slate')
 for y in BOUND:
  p=at(g,(WATER_A+WATER_B)/2,y,-1.243)
  g.box(*p,4.851,.59,1.247,'Granite')
 for u in CROSS:bridge(g,u)
def bridge(g,c):
 # The white stone balustrades use ornamented caps, aprons and a row of
 # vertical balusters, with a solid openwork body so props cannot pass.
 for s in [-1,1]:
  y=c+s*(half(c)-.261)
  a=at(g,10.211,y,.073 if c in FOOT else .217);b=at(g,23.737,y,.073 if c in FOOT else .217)
  v=b-a
  L=np.linalg.norm(v)
  angle=degrees(atan2(v[1],v[0]))
  n=max(3,round(L/1.987))
  for i in range(n+1):
   p=a+v*i/n
   for h,r,k,d in [(0,.365,'Portal',.193),(.193,.258,'IvoryGable',.741),(.934,.331,'Lime',.084),(1.018,.283,'Academy',.112),(1.13,.204,'Lime',.087)]:
    g.box(*p+[0,0,h],r,r,d,k,angle,False)
   g.box(*p,.31,.31,1.192,None,angle,'base')
   if i==n:continue
   q=p+v/n
   g.beam(p+[0,0,.182],q+[0,0,.182],.189,.218,'Portal',False)
   g.beam(p+[0,0,.907],q+[0,0,.907],.21,.174,'Academy',False)
   g.beam(p+[0,0,1.01],q+[0,0,1.01],.238,.04,'IvoryGable',False)
   g.beam(p+[0,0,.564],q+[0,0,.564],.152,.916,None,'base')
   for j in range(1,8):g.box(*(p+(q-p)*(j/8.))+[0,0,.279],.097,.121,.544,'Lime',angle,False)
  # Reflective steel balls flank the vehicle entry. They leave the full
  # centre lane open and allow a normal player to walk up either bank.
  if c in AVENUES:
   for x in [5.804,22.808]:
    p=at(g,x,c+s*(HALF-.384),.221)
    g.pole(*p,.158,.129,'Granite',10,'base')
    rr=.211
    for i in range(6):
     a,b=-pi*.5+pi*i/6,-pi*.5+pi*(i+1)/6
     g.pole(*p+[0,0,.286+rr*sin(a)],rr*max(.27,cos(a)),rr*(sin(b)-sin(a)),'Silver',12,False,rr*max(.27,cos(b)),.927+1.03*sin(a+.11)**2)
    g.pole(*p+[0,0,.101],rr,.369,None,9,'metal')

def access(g):
 # Recovery ledges for the shallow stream. Slightly slant them with each
 # road segment, keeping all five rises at or below .205 m.
 for j,y in enumerate(LEDGES):
  lengths=(.406,.364,.36,.358,.363)
  x0=at(g,WATER_A,y,.017)
  x1=at(g,WATER_A+.5,y,.017)
  angle=degrees(atan2((x1-x0)[1],(x1-x0)[0]))
  dx=-.09
  for i,d in enumerate(lengths):
   q=x0+V(dx+d/2,0,-1.208)@rot(angle)
   g.box(*q,d,1.584,1.208-(i+1)*.182,'OldGranite',angle,'base')
   dx+=d
  w=V(0,.761,0)@rot(angle)
  for s in [-1,1]:
   a=x0+s*w;b=a+V(1.637,0,-.786)@rot(angle)
   g.rod(a+[0,0,-.19],a+[0,0,.95],.032,'Steel',7,'metal')
   g.rod(b+[0,0,-.327],b+[0,0,.95],.032,'Steel',7,'metal')
   g.rod(a+[0,0,.95],b+[0,0,.95],.031,'Silver',7,'metal')
 # Close the stream at both ends, with a walkable deck over the short
 # transition from the excavated displacement to the existing ground.
 for j,edge in enumerate(BOUND):
  s=-1 if not j else 1
  for a,b,z,k in [(4.993,10.404,.102,'Portal'),(10.404,23.23,.057,'Granite'),(23.23,28.017,.067,'MossPaver')]:
   y0,y1=sorted([edge,edge+s*4.984])
   q=np.array([at(g,a,y0,z),at(g,b,y0,z),at(g,b,y1,z),at(g,a,y1,z)])
   g.block(np.vstack([q-[0,0,1.685],q]),k,'base')
  start=at(g,12.87,edge+.347*s,.053);end=at(g,21.94,edge+.347*s,.053)
  g.rail(start,end,1.07,'Steel',5)
def light(g,q,yaw,flag=False):
 # Slim painted posts with offset, tapered luminaires. The red and white
 # pennants face the oncoming foot traffic in both directions.
 def pt(x,y,z):return q+V(x,y,z)@rot(yaw)
 g.box(*pt(0,0,-.043),.344,.328,.125,'Zinc',yaw,'metal')
 g.pole(*pt(0,0,.08),.139,.513,'Steel',10,'metal',.099)
 g.pole(*pt(0,0,.582),.093,5.836,'TreeWhite',11,'metal',.05)
 g.rod(pt(0,0,6.374),pt(-.306,0,6.813),.054,'Steel',10,'metal')
 g.rod(pt(-.306,0,6.813),pt(-1.089,0,7.019),.054,'Steel',10,'metal')
 g.beam(pt(-1.066,0,7.078),pt(-1.908,0,7.168),.312,.169,'Steel','metal')
 g.beam(pt(-1.122,0,6.989),pt(-1.824,0,7.059),.268,.041,'WhiteLED',False)
 for sx in [-1,1]:
  for sy in [-1,1]:g.pole(*pt(sx*.12,sy*.117,.076),.018,.042,'Steel',6,False)
 if not flag:return
 for h in [2.56,3.956]:g.box(*pt(.458,0,h),1.013,.064,.044,'Zinc',yaw,'metal')
 g.box(*pt(.316,0,2.607),.362,.046,1.339,'ZzWhite',yaw,'metal')
 g.box(*pt(.721,0,2.607),.442,.047,1.339,'FasciaRed',yaw,'metal')
 for side in [-1,1]:
  a=yaw+180*(side==1)
  g.sign(pt(.719,.033*side,3.299),'诚信求是',.194,.985,a,'Snow',font='ink',size=62,vertical=True)
  g.sign(pt(.316,.033*side,3.135),'笃学致公',.178,.938,a,'BlueSign',font='ink',size=62,vertical=True)
  g.sign(pt(.316,.033*side,3.797),'NAU',.259,.086,a,'BlueSign',font='latin',size=46)
def cone(g,q):
 g.box(*q,.358,.358,.05,'RoofDark',13.,'base')
 for z0,z1,k in [(.05,.278,'Orange'),(.278,.373,'Snow'),(.373,.502,'Orange'),(.502,.551,'Snow'),(.551,.66,'Orange')]:
  g.pole(*q+[0,0,z0],.153-.185*z0,z1-z0,k,10,False,.153-.185*z1)
 g.pole(*q+[0,0,.049],.137,.61,None,7,'base',.042)
def street(p):
 g=Geo('sup_runbank',xyz([-157.,650.,4.797]),A)
 def ground(x,y):
  return (spot(road(y)+x,y)-g.anchor)@g.matrix.T/(M*M)
 rng=np.random.default_rng(923)
 idx=0
 for ix,(d,y0,y1,delta)in enumerate([(-7.626,478.3,789.,12.68),(5.938,512.267,788.,10.56),(11.681,516.551,787.,12.94),(22.147,511.873,788.,11.168)]):
  for j,y in enumerate(np.arange(y0,y1,delta)):
   if ix and (cross(y-.994)or cross(y+.994)or cross(y)):continue
   if not ix and (abs(y-610.81)<7.3 or abs(y-544.4)<6.2):continue
   if ix==2 and min(abs(y-Y)for Y in [*LEDGES,*LIGHTS])<2.423:continue
   if ix==1 and min(abs(y-Y)for Y in [602.317,753.663])<.932:continue
   if ix==3 and y>759:continue
   r=rng.uniform(-.122,.122)
   q=ground(d+r,y) if not ix else at(g,d+r,y,[0.,.127,.01,-.048][ix])
   h=(8.591,8.444,6.523,7.611)[ix]+rng.uniform(-1.313,1.868)
   k=('tree_B','tree_A','crown0','tree_A','willow' if ix in [2,3] else 'crown2')[(j+ix)%5]
   tree(g,*q,h,k,idx*65.659,rng.uniform(.746,.933))
   if ix==1:
    g.box(*q+[0,0,-.019],.94,.95,.059,'Lime',solid=False)
    g.box(*q+[0,0,.041],.833,.837,.012,'Soil',solid=False)
   idx+=1
 # Rounded bushes and saplings are kept off the path and away from the
 # bridge's swept approaches, extending the existing planting beyond it.
 for j,y in enumerate(np.arange(511.58,789.,3.89)):
  if min(abs(y-c)-half(c)for c in CROSS)<1.21:continue
  ix=int(j%6 in [2,4,5])
  d=[22.145,11.651][ix]+rng.uniform(-.35,.35)
  if ix and min(abs(y-c)for c in [*LEDGES,*LIGHTS])<1.61:continue
  q=at(g,d,y,.034 if ix else -.052)
  k='shrubL' if j%2 else 'shrubC'
  h=rng.uniform(.641,1.355) if ix else rng.uniform(1.283,2.114)
  # A small leafy hedge gets one central, tapered collision volume.
  # The individual outer twigs are thinner than the Source physics limit.
  count=len(g.coll['wood'])
  tree(g,*q,h,k,idx*126.44,.776)
  del g.coll['wood'][count:]
  g.pole(*q-[0,0,.073],.157*h,h*.852,None,8,'wood',.238*h)
  idx+=1
 for j,y in enumerate(LIGHTS):
  diff=(road(y+1.)-road(y-1.))/2.
  angle=-degrees(atan2(diff,1.))
  light(g,at(g,11.452,y,.049),angle,j%2==1)
 for j,y in enumerate([534.283,565.086,614.186,677.743,720.685,751.83,782.04]):
  cone(g,at(g,6.894,y,.15))
 for j,(y,k)in enumerate(CARS):
  # Take the tangent after projection to match the bend at station 10.
  pts=[xy([road(u)+3.248,u])for u in [y-2.682,y+2.682]]
  yaw=degrees(atan2(*(pts[1]-pts[0])[::-1]))
  park(p,k,road(y)+3.248,y,yaw)
 for y in [602.317,753.663]:
  wayfinding(g,*ground(-6.137,y),90.,[('润园餐厅','Runyuan Canteen',-1),('润园学生公寓','Runyuan Dormitories',1),('北 门','North Gate',1)])
 g.pin('润园河边步道',at(g,8.946,759.,.235),-86.)
 g.finish(p,ao=5,step=1693)
LIGHTS=[536.669,579.438,617.947,655.545,684.317,732.227,760.037,785.474]
LEDGES=[529.093,574.774,610.735,649.768,686.079,723.461,753.881,780.045]
CARS=[(532.991,'car3'),(559.962,'car1'),(571.061,'car0'),(578.96,'car3'),(609.638,'car2'),(615.34,'car0'),(651.133,'car1'),(660.172,'car4'),(682.283,'car2'),(704.923,'campusvan'),(712.699,'car0'),(752.443,'car3'),(759.573,'car1'),(782.007,'car3')]
def build():
 p=Pack('brook')
 materials()
 g=plan()
 channel(g);access(g)
 # Keep the footway self-contained so the engine can cull the
 # water and retaining wall independently of the walking surface.
 lane=Geo('sup_footway',g.anchor,A)
 lane.special=[v for v in g.special if v[2][0].startswith(b'n2_bankday')]
 g.special=[v for v in g.special if not v[2][0].startswith(b'n2_bankday')]
 lane.finish(p,ao=0,solid=False,limit=420)
 g.finish(p,ao=6,step=1595)
 street(p)
 p.save()
if __name__=='__main__':build()
