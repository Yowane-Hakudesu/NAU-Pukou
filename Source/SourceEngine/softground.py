"""Terrain illumination, underside absorption and shore staining for Source.
For transport, rays hit structural geometry, tree cluster hulls, and street objects.
One direct disk visibility sample per texel and an interleaved cosine hemisphere
are stored separately so the terrain and the window print can be tuned together.
"""
from daylight import *
CACHE_DIR=DEV/'groundlight_east'
def wetbeds(scene):
 bed=[]
 for o in scene.a.objects:
  if not any(k in WATER for k in o['mats']):continue
  if o['group'].split('/')[0] not in ('water','back') or o['group'].startswith('water/实拍'):continue
  T,K,_=scene.tris(o,False)
  N,A=raw_norm(T);keep=WET[K]&(N[:,2]>.86)
  if keep.any():bed.append(T[keep])
 return np.concatenate(bed)
def trace(scene,light,beds,a,b,n=2048):
 u=SIDE*.25
 s=n/u;pad=16
 x0=LEFT+a*u-pad/s;y1=TOP-(3-b)*u+pad/s
 extent=n+2*pad;size=(extent,extent)
 z=np.full(size,-99.,'f');m=np.zeros(size,'u2')
 draw_grounds(z,m,x0,y1,s)
 H=np.full(size,-99.,'f')
 draw(beds,None,H,None,x0,y1,s)
 # Wet at the rim. Water in the map itself stays at its graded elevation.
 depth=np.where(H>-80,H-z,-12.).astype('f')
 depth=np.clip((depth+.18)*91.5,0,255).astype('B')
 floor=np.maximum(z,-60.)
 x=x0+(np.arange(extent,dtype='f')+.5)/s
 y=y1-(np.arange(extent,dtype='f')+.5)/s
 xx,yy=np.meshgrid(x,y)
 P=np.stack([xx,yy,floor+.083],axis=2).astype('f')
 del xx,yy,m,H,floor
 hit=np.zeros(size,'B')
 dist=hit.copy()
 for k in range(0,extent,48):
  q=P[k:k+48].reshape(-1,3)
  result=light.s.run(q,np.ascontiguousarray(np.broadcast_to(SUN,q.shape)),dists=np.full(len(q),128.,'f'),query='DISTANCE',output=1)
  dst=result['tfar'].reshape(-1,extent)
  hit[k:k+48]=np.where(result['geomID'].reshape(-1,extent)<0,0,np.where(result['geomID'].reshape(-1,extent)==1,2,1))
  dist[k:k+48]=np.minimum(255.,dst*10.).astype('B')
 # Interleave sample directions and use cosine-weighted hemispheres for AO.
 Q=P.reshape(extent//2,2,extent//2,2,3).mean((1,3))
 Q[:,:,2]+=.035
 accum=np.empty(Q.shape[:2],dtype='f')
 rng=np.random.default_rng(a*15101+b*1691+81)
 for k in range(0,len(Q),96):
  q=np.ascontiguousarray(Q[k:k+96].reshape(-1,3))
  r=rng.random(len(q),dtype='f')*6.2831853
  total=np.zeros_like(r)
  steps=int(os.getenv('NAU_GROUND_SKY','12'))
  for i in range(steps):
   h=math.sqrt((i+.3)/steps);rad=math.sqrt(1.-h*h)
   angle=r+2.3999632*i
   d=np.stack([np.cos(angle)*rad,np.sin(angle)*rad,np.full_like(r,h)],axis=1)
   v=light.distance(q,d,15.)
   total+=np.clip((1.-v/15.)/(1.+.415*v),0.,1.)
  accum[k:k+96]=total.reshape(-1,len(Q))/steps
 ao=np.clip(cv2.GaussianBlur(accum,(5,5),.84)*255.,0.,255.).astype('B')
 np.savez(CACHE_DIR/f'v{a}{b}.npz',hit=hit,dist=dist,ao=ao,depth=depth)
def build():
 CACHE_DIR.mkdir(exist_ok=True,parents=True)
 scene=World()
 light=Sun(scene,terrain=False)
 beds=wetbeds(scene)
 for b in (1,2,0,3):
  for a in (1,2,0,3):
   if (CACHE_DIR/f'v{a}{b}.npz').exists() and '--force' not in sys.argv:continue
   t=time.monotonic();trace(scene,light,beds,a,b,int(os.getenv('NAU_GROUND_RAYS','2048')))
   print('Ground',a,b,round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':
 init();cv2.setNumThreads(2)
 if '--trace'in sys.argv:build()


def grade(out,tone,a,b,clip):
 src=CACHE_DIR/f'v{a}{b}.npz'
 size=len(out);fac=(size-2*clip)
 with np.load(src)as f:
  hit,dist,ao,depth=[f[k] for k in ('hit','dist','ao','depth')]
 s=(len(hit)-32)/(SIDE*.25)
 def large(image,filter=cv2.INTER_LINEAR):
  # Render final tile with consistent edge bleeding for the texture mips.
  r=fac/(len(hit)-32)
  M=np.array([[r,0,clip-(16-.5)*r-.5],[0,r,clip-(16-.5)*r-.5]],'f')
  return cv2.warpAffine(image,M,(size,size),flags=filter,borderMode=cv2.BORDER_REPLICATE)
 # Hand-sized clumps of leaf light beneath trees, with penumbrae
 # increasing with the distance from the grass to the occluder.
 rng=np.random.default_rng(9653)
 n=len(hit)
 mottles=np.zeros_like(hit,'f')
 for k,p in [(523,.72),(1018,.45),(298,.33)]:
  grid=rng.standard_normal((4*k+1,4*k+1),dtype='f')
  striped=grid[(3-b)*k:(4-b)*k+1,a*k:(a+1)*k+1]
  c=np.linspace(-15.5*k/(n-32),(n-16.5)*k/(n-32),n,dtype='f')
  mottles+=cv2.remap(striped,*np.meshgrid(c,c),interpolation=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)*p
 strength=np.where(hit==2,np.clip(.735+mottles*.355,.012,1.),(hit==1)*1.).astype('f')
 penumbra=np.minimum(dist.astype('f')*.0068,1.)
 soft=cv2.GaussianBlur(strength,(0,0),s*.307)
 field=cv2.GaussianBlur(strength,(0,0),s*.13)
 shadow=large(np.rint((field+penumbra*(soft-field))*255.).astype('B'))
 shade=large(cv2.resize(ao,(n,n),interpolation=cv2.INTER_LINEAR))
 wet=large(depth)
 del strength,penumbra,field,soft,mottles
 for iy in range(0,size,160):
  sl=slice(iy,iy+160)
  block=out[sl].astype('f')
  o=shade[sl,:,None].astype('f')/255.
  q=shadow[sl,:,None].astype('f')/255.
  ratio=(1.-q*np.array([.351,.304,.228],'f'))*(1.-.319*o)
  block*=ratio
  d=wet[sl,:,None].astype('f')/91.5
  rim=np.clip(d*3.9,0.,1.)
  lum=block.mean(2,keepdims=True)
  # Silt, stones and the wet band remain visible through shallow refraction.
  dry=block*(1.-rim*.22)
  channel=np.clip((d-.12)*.71,0.,1.)
  bed=(np.array([.76,.766,.62],'f')*lum*.8+np.array([8.,9.,14.],'f'))*(1.-channel*.62)
  bed+=np.array([4.,27.,26.],'f')*channel
  out[sl]=np.clip(dry+rim*(bed-dry)+.5,0.,255.).astype('B')

