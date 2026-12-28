"""Rounded planted forms beside the two shallow Deyi pools."""
from compile_models import *
from daylight import SUN
import math

def nursery(folder):
 # Two impostor views for distant topiary. Keep the full planted forms for
 # the two bookends of the Deyi elevation.
 for angle in ['side','top']:
  k='garden_ball_'+angle
  if k not in NAMES:NAMES.append(k)
  tex=np.array(Image.open(folder/('topiary_'+angle+'.png')).convert('RGBA').resize((512,512),Image.Resampling.LANCZOS))
  tex[:,:,:3]=np.clip(tex[:,:,:3].astype('f')*np.array([1.197,1.224,1.074],'f'),0,255)
  flat(k,tex,surface='foliage',alpha=True,extra={'$alphatest':1,'$alphatestreference':'.29','$allowalphatocoverage':1})
 path=ROOT/'Textures'/'Flora'
 img=np.array(Image.open(path/'tree_small_02_leaves_diff_1k.png').convert('RGB').resize((512,512),Image.Resampling.LANCZOS))
 alpha=np.array(Image.open(path/'tree_small_02_leaves_alpha_1k.png').convert('L').resize((512,512),Image.Resampling.LANCZOS))
 # First compound leaf on the upper left section of the plant atlas.
 for k,shade in enumerate([.399,.583,.762,.946,1.112]):
  name='osmanthus_'+str(k)
  if name not in NAMES:NAMES.append(name)
  tex=np.dstack([np.clip(img*np.array([.792,.913,.876],'f')*shade,0,255).astype('B'),alpha])
  flat(name,tex,surface='foliage',alpha=True,extra={'$alphatest':1,'$alphatestreference':'.28','$allowalphatocoverage':1})
def spec(seed):
 rng=np.random.default_rng(seed)
 # Slightly flattened south-facing tea olives with exposed basal stems.
 theta=np.arange(40)*math.tau/40.
 phi=np.linspace(-1.22,1.538,22)
 aa,v=np.meshgrid(theta,phi)
 S=np.stack([np.cos(aa)*np.cos(v),np.sin(aa)*np.cos(v),np.sin(v)],axis=-1).reshape(-1,3)
 P=S*(1.+rng.uniform(-.039,.052,(len(S),1)))
 radius=np.array([2.256,2.146,1.839],'f')
 centre=np.array([.0,.0,2.218])
 q=np.arange(len(P)-40)
 corners=np.c_[q,q-q%40+(q+1)%40,q-q%40+(q+1)%40+40,q+40]
 idx=corners[:,[0,1,2,2,3,0]].reshape(-1,3)
 low=np.arange(40)
 p0=len(P);p1=p0+1
 P=np.vstack([P,[0,0,-.938],[0,0,1.]])
 idx=np.vstack([idx,np.stack([low,(low-1)%40,np.full(40,p0)],1),np.stack([low+p0-40,(low+1)%40+p0-40,np.full(40,p1)],1)])
 core=P[idx]
 light=np.clip(core@SUN,.0,1.)
 edge=KEYS.index('Leaf0')
 K=np.full(len(core),edge,'i')
 uv=ramp_uv(K,.49+.654*light+.221*core[:,:,2])
 yield core*radius+centre,uv,np.full(len(uv),NAMES.index('ramp'),'i')
 # A continuous circumference of bark in world space with a gentle taper.
 ring=np.arange(14)*math.tau/14
 a=np.repeat(ring,2)
 zz=np.tile([.016,2.8],len(ring))
 trunk=np.stack([np.cos(a)*(.242-zz*.044),np.sin(a)*(.242-zz*.044),zz],1)
 idx=(np.arange(len(ring))[:,None]*2+np.array([0,2,3,3,1,0])).reshape(-1,3)
 uv=np.stack([np.floor(idx/2)/14.,idx%2],axis=-1)
 yield trunk[idx%len(trunk)],uv,np.full(len(uv),NAMES.index('stem'),'i')
 n=3336
 # Even, non-grid distribution, with tiny displacements on each brush tip.
 a=np.arange(n)*(math.sqrt(5.)-1)*math.pi + rng.uniform(-.12,.12,n)
 h=np.linspace(-.96,.9999,n)
 sph=np.sqrt(1.-h*h)
 N=np.stack([sph*np.cos(a),sph*np.sin(a),h],1)
 before=centre+radius*N*rng.uniform(1.013,1.076,(n,1))
 E=np.stack([-np.sin(a),np.cos(a),np.zeros(n)],axis=-1)
 B=np.cross(N,E)
 rot=rng.uniform(-1.2,1.2,(n,1))
 W=(np.cos(rot)*E+np.sin(rot)*B)*rng.uniform(.137,.239,(n,1))
 H=(np.cos(rot)*B-np.sin(rot)*E+N*rng.uniform(.079,.675,(n,1)))*rng.uniform(.223,.387,(n,1))
 F=np.stack([before-W-H,before+W-H,before+W+H,before-W+H],axis=1)
 L=np.clip((N@SUN)*.601+.437+N[:,2]*.294+rng.normal(.0,.144,n),0.,1.)
 I=[0,1,2,2,3,0]
 uv=np.array([[.006,.453],[.271,.453],[.271,.991],[.006,.991]],'f')[I].reshape(-1,3,2)
 yield F[:,I].reshape(-1,3,3),np.tile(uv,(n,1,1)),np.repeat(np.round(L*4).astype('i')+NAMES.index('osmanthus_0'),2)
def library_pair(scene,pool):
 locations=[p for p in scene.ids['topiary']if abs(p[3]-2.47)<.0001 and abs(p[5]-2.05)<.0001]
 assert len(locations)==2
 for j,p in enumerate(locations):
  T,U,J=(np.concatenate(parts)for parts in zip(*spec(8701+j)))
  T=T.astype('f')
  N,A=raw_norm(T)
  assert A.min()>1.e-6 and np.isfinite(U).all()
  pool.count+=1;name=f'grove_{pool.count:04d}'
  pool.send(name,T*HU,np.repeat(N[:,None,:],3,axis=1),U.astype('f'),J)
  pool.instance(name,xyz(p[:3]),fade=0,src='得一书前 · 球冠桂')

