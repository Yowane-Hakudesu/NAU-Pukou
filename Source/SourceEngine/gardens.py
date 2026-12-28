"""Pond bank pass: lotus leaves/flowers, reed blade fans and terracotta pots.
All cutouts are projections of the same hand-built foliage as the Blender file.
There are no camera-facing entities, file downloads, or particle dependencies."""
from compile_models import *
from daylight import SUN
TYPES=['reed','reed','rush','rush','shortgrass','meadow','salvia','salvia',
       'flower0','flower0','flower1','flower1','flower2','flower2','flower3','flower3']
SURFACE='watergarden'
def floral(scene,slot):
 key=TYPES[slot]
 T,K,U=scene.base(key)
 if key.startswith('flower'):
  ok=np.array([k.startswith(('Leaf','Petal'))for k in KEYS])[K]
  T,K=T[ok],K[ok]
 return T,K
def view(T,slot):
 lo=T.min((0,1));hi=T.max((0,1))
 if slot>=6 and slot%2:
  X,Y,Z=0,1,2
 else:X,Y,Z=0,2,1
 rot=slot%2 if slot<4 else 0
 for_pick=T.copy()
 if rot:
  dx=T[:,:,0];dy=T[:,:,1];a=1.112
  for_pick[:,:,0]=math.cos(a)*dx-math.sin(a)*dy
  for_pick[:,:,1]=math.sin(a)*dx+math.cos(a)*dy
 if Z==1:for_pick[:,:,1]*=-1
 p=for_pick[:,:,[X,Y,Z]].copy()
 cx,cy=.5*(p.min((0,1))+p.max((0,1)))[:2]
 size=max(np.ptp(p,axis=(0,1))[:2])*1.091
 return p,cx,cy,size
def slate(scene,i,side):
 T,K=floral(scene,i)
 N,A=raw_norm(T)
 P,cx,cy,size=view(T,i)
 h=side*2
 # Orthographic depth and triangle-index passes with 2x oversampling.
 z=np.full((h,h),-99.,'f');tid=np.zeros((h,h),'u2')
 assert len(T)<65535
 draw(P,np.arange(len(P),dtype='u2'),z,tid,cx-size*.5,cy+size*.5,h/size)
 level=T[:,:,2].mean(1)
 height=np.clip((level-T[:,:,2].min())/max(.04,np.ptp(T[:,:,2])),0.,1.)
 facing=np.abs(np.einsum('ij,j->i',N,SUN))
 col=RGB[K]
 shade=(.611+.473*height+.283*facing)
 if i in (0,1,2,3):shade*=.933
 if i>=6:shade*=1.126
 hue=col*shade[:,None]
 # Light through a leaf changes its hue along its stem.
 hue[:,1]+=7.*height
 visible=z>-98.
 color=np.zeros((h,h,4),'B')
 color[:,:,:3]=np.clip(hue[tid],0.,255.)
 color[:,:,3]=visible*255
 # Dilation keeps blade tips dark green at grazing angles under BC filtering.
 for j in range(3):
  x=color[:,:,j]
  x[~visible]=0
  x[~visible]=cv2.dilate(x,np.ones((7,7),'B'))[~visible]
 if i<6:color[:,:,3]=cv2.dilate(color[:,:,3],np.ones((2,2),'B'))
 asset=cv2.resize(color,(side,side),interpolation=cv2.INTER_AREA)
 asset[:,:,3]=np.minimum(asset[:,:,3].astype('f')*1.29,255).astype('B')
 return asset
def bake(scene,side=512):
 matrix=np.zeros((4*side,4*side,4),'B')
 for i in range(len(TYPES)):
  a,b=i//4,i%4
  matrix[a*side:(a+1)*side,b*side:(b+1)*side]=slate(scene,i,side)
 flat(SURFACE,matrix,surface='foliage',alpha=True,extra={'$alphatest':1,'$alphatestreference':'.365','$allowalphatocoverage':1})
 Image.fromarray(matrix).resize((1024,1024)).save(DEV/'rushes.png')
 # Contact shadow in the paving under the pots. Blend smoothly onto the stone.
 y,x=np.mgrid[-1.:1.:128j,-1.:1.:128j]
 shadow=np.zeros((128,128,4),'B');shadow[:,:,:3]=[17,22,31]
 shadow[:,:,3]=np.rint(174*np.clip(1.-np.sqrt(x*x+y*y),0.,1.)**1.29).astype('B')
 flat('pot_ao',shadow,alpha=True,extra={'$translucent':1})
def cards(scene,key):
 start=TYPES.index(key)
 V=[];Q=[];J=[]
 def put(i,p):
  ix=np.array([[0,1,2],[0,2,3]])
  q=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
  q[:,0]=(i%4+.007+q[:,0]*.986)*.25
  q[:,1]=.75-i//4*.25+.25*(.007+q[:,1]*.986)
  V.extend(np.asarray(p)[ix]);Q.extend(q[ix]);J.extend([NAMES.index(SURFACE)]*2)
 # Stagger four tapered fans instead of a pair of vertical intersecting planes.
 cnt=4 if key=='reed' or start>=6 else 3 if key=='rush' else 2
 for a in range(cnt):
  i=start+(a%2 if start<4 else 0)
  T,K=floral(scene,i)
  _,cx,cy,size=view(T,i)
  half=size*.5;t=math.pi*(a+.13*(a%2))/cnt
  sep=(a%2-.5)*size*(.142 if start<6 else .225)
  right=np.array([math.cos(t),math.sin(t),0.])
  fore=np.array([-right[1],right[0],0.])
  def z(v):return cy+half*v
  def corner(u,v):
   lean=sep+half*(.178 if a%2 else -.19)*v
   return right*(cx+u*half*(.89+.105*v))+fore*lean+[0,0,z(v)]
  put(i,[corner(-1,-1),corner(1,-1),corner(1,1),corner(-1,1)])
 if start>=6:
  _,cx,cy,L=view(T,start+1)
  h=np.percentile(T[:,:,2],75)
  put(start+1,[[cx+u*L*.5,cy+v*L*.5,h+(u+v)*.006]for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 return np.array(V,'f'),np.array(Q,'f'),np.array(J,'i')
def pot_ao(V):
 n=len(V)
 coord=np.array([[0,0],[1,0],[1,1],[0,1]],'f')[[[0,1,2],[0,2,3]]]
 p=np.empty((2,3,3),'f')
 p[:,:,:2]=(coord-.5)*[.53,.39]+[-.06,.009]
 p[:,:,2]=.010
 return (p+V[:,None,None,:3]).reshape(-1,3,3),np.tile(coord,(n,1,1)),np.full(n*2,NAMES.index('pot_ao'),'i')
def move(P,T):
 V=T[None,:,:,:]*P[:,None,None,3:6]
 c=np.cos(P[:,6,None,None]);s=np.sin(P[:,6,None,None])
 x=V[:,:,:,0].copy();y=V[:,:,:,1].copy()
 V[:,:,:,0]=x*c-y*s;V[:,:,:,1]=y*c+x*s
 return (V+P[:,None,None,:3]).reshape(-1,3,3)
def geometry(scene,key,P):
 if key in TYPES:
  T,U,J=cards(scene,key)
  yield move(P,T),np.tile(U,(len(P),1,1)),np.tile(J,len(P))
  if not key.startswith('flower'):return
 T,K,_=scene.base(key)
 if key.startswith('flower'):
  sel=np.array([k in ('Terracotta','Clay','Soil')for k in KEYS])[K]&(T[:,:,2].mean(1)<.191)
  T,K=T[sel],K[sel]
  yield pot_ao(P)
 for a in range(0,len(P),max(1,16000//len(T))):
  p=P[a:a+max(1,16000//len(T))]
  V=move(p,T);k=np.tile(K,len(p))
  N,A=raw_norm(V)
  ok=A>.0000011
  V,N,k=V[ok],N[ok],k[ok]
  height=V[:,:,2]-np.repeat(p[:,2],len(T))[ok,None]
  t=.644+.372*(N@SUN).clip(0.,1.)+.087*N[:,2]+.151*np.clip(height.mean(1)*3.,0.,1.)
  if key.startswith('lotus'):
   t+=.102
   t+=.207*np.maximum(0.,N[:,2])
  if key.startswith('flower'):t+=.165
  b=t[:,None]+np.clip(height*.518,-.13,.095)
  yield V,ramp_uv(k,b),np.zeros(len(k),'i')

def clusters(scene):
 # Batch within small ENU cells so a single twig never draws the entire lake.
 buckets=defaultdict(list)
 for k,g,items in scene.scene['instances']:
  if k not in TYPES and not k.startswith(('bambooSpray','lotus','litter')):continue
  if k=='shortgrass' and len(items)>1500:
   items=items[::2]
  positions=np.array([p for p in items if scene.around(p)],'f')
  if not len(positions):continue
  if k=='lotus0':positions[:,2]+=.012
  if k.startswith(('litter','shortgrass','meadow')):
   floor=scene.surface(*positions[:,:2].T)
   pick=np.abs(positions[:,2]-floor)<.45
   positions[pick,2]=floor[pick]+(.012 if k.startswith('litter')else -.004)
  if k.startswith('litter'):fade=46
  elif k in ('shortgrass','meadow'):fade=64
  elif k in ('reed','rush'):fade=162
  elif k.startswith('lotus'):fade=118
  elif k in ['salvia','bambooSpray']:fade=152
  else:fade=133
  cell=109 if fade>120 else 66 if fade>70 else 76
  ij=np.floor((positions[:,:2]-ORIENT[:2])/cell).astype('i')
  bins=ij[:,0]+128*ij[:,1]
  for j in np.unique(bins):
   p=positions[bins==j]
   bucket=buckets[(fade,int(j))]
   for V,U,J in geometry(scene,k,p):bucket.append((V,U,J,k))
 return buckets
def bank():
 init()
 scene=World()
 if SURFACE not in NAMES:NAMES.extend([SURFACE,'pot_ao'])
 if '--build' not in sys.argv:bake(scene)
 if '--atlas'in sys.argv:return
 pool=Pool('garden',n=1)
 groups=clusters(scene)
 print('Garden',len(groups),'clusters',flush=True)
 for (fade,coarse),parts in sorted(groups.items()):
  T,U,J=[np.concatenate(z) for z in zip(*[p[:3]for p in parts])]
  if not len(T):continue
  for ix in np.array_split(np.arange(len(T)),(len(T)+15999)//16000):
   pool.count+=1;model=f'garden_{pool.count:04d}'
   V=xyz(T[ix]);a=(V.max(axis=(0,1))+V.min(axis=(0,1)))*.5
   N,A=raw_norm(T[ix])
   pool.send(model,V-a,np.repeat(N[:,None,:],3,axis=1),U[ix],J[ix])
   pool.instance(model,a,fade=fade,src=' '.join(sorted(set(p[-1]for p in parts))))
 pool.done()
if __name__=='__main__':bank()

