"""PBR sun prints for the Source port. Penumbra, contact AO and weathering are
sampled in the original world frame, then stored in chart-space VTFs. LOD
filters do not leak black into neighbouring windows.
"""
from sunprints import *
from functools import lru_cache
cv2.setNumThreads(2)
VTX=STORE/'indices'
def chartname(index):return 'sun_%02d'%index
def charts():
 with np.load(STORE/'charts.npz') as src:return {k:src[k] for k in src.files}
def indices(d):
 VTX.mkdir(exist_ok=True,parents=True)
 registry=json.loads((STORE/'registry.json').read_text(encoding='utf8'))
 pageCount=int(d['page'].max())+1
 for j,(ident,count,name) in enumerate(registry):
  ix=np.flatnonzero(d['owner']==j)
  if not len(ix):continue
  pad=d['pad'][ix,None,None,None]
  span=d['wh'][ix,None,None,:]-2*pad-1
  local=d['rect'][ix]*span+pad+.5
  local=np.where(d['turn'][ix,None,None,None],local[:,:,:,::-1],local)
  uv=(local+d['xy'][ix,None,None,:])/SIZE
  uv[:,:,:,1]=1.-uv[:,:,:,1]
  assert uv.min()>=0. and uv.max()<=1.
  verts=np.stack([d['first'][ix],d['second'][ix]],axis=1).ravel()
  pages=np.repeat(d['page'][ix],2)
  idx,v=np.unique(verts,return_index=True)
  np.savez(VTX/(ident+'.npz'),idx=idx,uv=uv.reshape(-1,3,2)[v].astype('f'),page=pages[v],count=pageCount)
 print('Index tables ready',pageCount,'pages',flush=True)
def apply(ident,mapping,mtls,okay,names):
 src=VTX/(ident+'.npz')
 if not src.is_file():return
 with np.load(src)as doc:
  ids=doc['idx']
  mask=okay[ids]
  dest=np.cumsum(okay)[ids[mask]]-1
  lookup=np.array([names.index(chartname(i))for i in range(int(doc['count']))],'i')
  mtls[dest]=lookup[doc['page'][mask]]
  mapping[dest]=doc['uv'][mask]
def groups(d,ids,limit=310000):
 sizes=d['wh'][ids].prod(axis=1)
 acc=0;start=0
 for j,n in enumerate(sizes):
  if acc+n>limit and start<j:
   yield ids[start:j];acc=0;start=j
  acc+=n
 if start<len(ids):yield ids[start:]
def pixels(shape):
 total=np.prod(shape,axis=1)
 row=np.repeat(np.arange(len(shape),dtype='i'),total)
 index=np.arange(len(row),dtype='i')-np.repeat(np.cumsum(total,dtype='i')-total.astype('i'),total)
 xy=np.stack([index%shape[row,0],index//shape[row,0]],axis=1).astype('f')
 return row,xy
def unit_uv(sizes):
 row,xy=pixels(sizes)
 t=xy/(sizes[row]-1).astype('f')
 return row,t
def sample(d,ix,dim):
 row,t=unit_uv(dim)
 j=ix[row]
 a=t*d['ext'][j]
 norm=d['normal'][j]
 origin=d['p'][j]+np.einsum('ij,ijk->ik',a,d['axis'][j])
 return origin+norm*.0085,norm
def shrink(a,ratio):
 return np.maximum(np.ceil((a-1.)*ratio).astype('i')+1,3)
def filtered(light,d,ix,pr):
 # Cast shadow rays at texel resolution and integrate softer, low-frequency
 # skylight on its own sampling lattice. No camera-dependent lighting.
 dims=d['wh'][ix]-2*d['pad'][ix,None]
 ao_dim=np.minimum(dims,shrink(d['ext'][ix]+1.,[7.2,5.2,3.0][pr]))
 q,n=sample(d,ix,ao_dim)
 amb=light.ambient(q,n,[48,36,28][pr],13.)
 del q,n
 sz=dims
 if sz.prod(1).max()>720000:sz=shrink(dims,.72)
 q,n=sample(d,ix,sz)
 direct=light.disk(q,n,[4,3,2][pr])
 del q,n
 splits=np.cumsum(ao_dim.prod(1))
 spans=np.cumsum(sz.prod(1))
 for idx,i in enumerate(ix):
  w,h=dims[idx]
  u,v=ao_dim[idx]
  r,s=sz[idx]
  j,k=splits[idx],spans[idx]
  a=amb[j-u*v:j].reshape(v,u)
  disk=direct[k-r*s:k].reshape(s,r)
  # Preserve contact around window mullions and physical overhangs.
  ao=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
  if r!=w or s!=h:disk=cv2.resize(disk,(w,h))
  if w>3 and h>3:
   ao=cv2.GaussianBlur(ao,(3,3),.66)
   disk=cv2.GaussianBlur(disk,(3,3),.53 if pr!=2 else .43)
  yield i,np.clip(ao,0.,1.),disk
def paste(image,d,i,body):
 pad=int(d['pad'][i]);x,y=d['xy'][i]
 tile=cv2.copyMakeBorder(body,pad,pad,pad,pad,cv2.BORDER_REPLICATE)
 if d['turn'][i]:tile=tile.transpose(1,0,2)
 h,w=tile.shape[:2]
 assert x+w<=SIZE and y+h<=SIZE
 image[y:y+h,x:x+w]=tile
def fetch(image,d,i):
 x,y=d['xy'][i];w,h=d['wh'][i]
 pad=d['pad'][i]
 a=image[y:y+w,x:x+h].transpose(1,0,2) if d['turn'][i] else image[y:y+h,x:x+w]
 return a[pad:-pad,pad:-pad]
def radiance(light,d,pg):
 path=STORE/f'rays_{pg:02d}.npy'
 if path.exists() and '--trace' not in sys.argv:
  arr=np.load(path,mmap_mode='r')
  if arr.shape==(SIZE,SIZE,2):return arr
 assert light is not None,pg
 ids=np.flatnonzero(d['page']==pg)
 pr=d['level'][ids[0]]
 rays=np.full((SIZE,SIZE,2),189,'B')
 begin=time.monotonic()
 for batch in groups(d,ids):
  for i,ao,disk in filtered(light,d,batch,pr):
   paste(rays,d,i,np.rint(np.stack([ao,disk],axis=-1)*255).clip(0,255).astype('B'))
 np.save(path,rays)
 print('  radiance',pg,'seconds',round(time.monotonic()-begin,2),flush=True)
 return rays
def readmap(k,tag,side):
 cache=STORE/'samplers';cache.mkdir(exist_ok=True,parents=True)
 hit=cache/(k+'_'+tag+'_'+str(side)+'.npy')
 p=ROOT/'Textures'/k/(k+'_'+tag+'.png')
 if hit.is_file() and hit.stat().st_mtime>=p.stat().st_mtime:return np.load(hit)
 x=cv2.imread(str(p),cv2.IMREAD_COLOR)
 q=np.ascontiguousarray(cv2.resize(x,(side,side),interpolation=cv2.INTER_AREA)[:,:,::-1])
 if tag=='BaseColor':
  # Boost the local contrast of shallow joints at atlas resolution.
  y=cv2.GaussianBlur(q,(0,0),1.31)
  q=cv2.addWeighted(q,1.36,y,-.36,0.)
 np.save(hit,q)
 return q
@lru_cache(72)
def surface(k,s):
 color=readmap(k,'BaseColor',s)
 nrm=readmap(k,'NormalGL',s)
 orm=readmap(k,'ORM',s)
 return color,nrm,orm
def material(d,i,ao,disk,pr):
 h,w=ao.shape;mat=d['mat'][i];k=KEYS[mat];orig=FAMILIES[k]
 side=[384,192,112][pr]
 tex,normal,orm=surface(orig,side)
 # Centre the original stone/brick UVs on the same mortar courses as the
 # Blender export. Sloping sills use tangent axes rather than a box projection.
 uv0=d['uv0'][i];sx,sy=d['ext'][i]
 u,v=uv0
 density=side/float(SPEC[orig]['metres'])
 if GRASS[mat]:density=side/8.7
 xx,yy=np.meshgrid((u+np.linspace(0.,sx,w,dtype='f'))*density-.5,-(v+np.linspace(0.,sy,h,dtype='f'))*density-.5)
 def sample(x):return cv2.remap(x,xx,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype('f')
 rgb=sample(tex)
 if k!=orig:
  rgb=rgb*(RGB[mat]/np.maximum(1.,RGB[KEYS.index(orig)]))
 normal=sample(normal)[:,:,:2]/127.5-1.
 orm=sample(orm)/255.
 n=d['normal'][i]
 c=max(0.,float(n@SUN))
 t=d['axis'][i]@SUN
 scale=1.47 if orig in ['College','Academy','Deyi','Council','Refec','Portal','Slate','RoofZinc']else .73
 bump=np.clip((normal[:,:,0]*t[0]+normal[:,:,1]*t[1])*scale,-.26,.27)
 direct=disk*np.maximum(0.,c+bump)
 spec=disk*np.clip(1.-orm[:,:,1],0.,1.)**2*max(0.,c-.05)
 # Shaded walls receive blue sky plus a quieter, warmer ground bounce.
 # Keep sufficient illumination under arcades and undercut cornices.
 a=np.clip(ao,0.,1.)
 sky=(.386+.169*n[2])*(.216+.784*a)
 indirect=.059+.033*(1.-n[2])
 energy=(sky[:,:,None]*np.array([.814,.974,1.227],'f')+np.array([1.06,1.,.83],'f')*indirect
        +direct[:,:,None]*np.array([1.130,1.015,.858],'f')+spec[:,:,None]*.12)
 energy*=np.clip(.46+.58*orm[:,:,:1],.42,1.)
 gain=1.
 if k in ['Deyi','Refec','Council']:gain=1.022
 if k in ['Grass','Clover','RoofGarden']:gain=1.044
 if k in ['Paver','MossPaver','Granite','Road']:gain=1.115
 if k in ['Slate','Zinc','Deck','WetSlate']:gain=1.08
 lit=rgb*gain*np.sqrt(np.maximum(.045,energy))
 # A continuous shoulder, chroma ratios retained, for the map HDR tonemapper.
 value=lit.max(axis=-1,keepdims=True)
 shoulder=202.+39.*(1.-np.exp(-np.maximum(0.,value-202.)/39.))
 lit*=np.minimum(1.,shoulder/np.maximum(.1,value))
 return np.clip(np.rint(lit),0,249).astype('B')
def color(d,pg,rad,write=True):
 start=time.monotonic()
 img=np.full((SIZE,SIZE,3),162,'B')
 ids=np.flatnonzero(d['page']==pg)
 pr=int(d['level'][ids[0]])
 for i in ids:
  data=fetch(rad,d,i).astype('f')/255.
  tile=material(d,i,data[:,:,0],data[:,:,1],pr)
  paste(img,d,i,tile)
 if write:
  name=chartname(pg)
  vtf(TEXTURES/name,img,clamp=True)
  surfaceopts={'$basetexture':'nau/'+name,'$nocull':1,'$model':1,'$surfaceprop':'concrete',
              '$detail':'nau/grain','$detailscale':[18,32,51][pr],'$detailblendfactor':'.049','$detailblendmode':'0'}
  vmt(TEXTURES/name,'UnlitGeneric',surfaceopts)
  Image.fromarray(img).resize((1024,1024),Image.Resampling.LANCZOS).save(STORE/(name+'.jpg'),quality=93)
 print('  color',pg,'seconds',round(time.monotonic()-start,2),flush=True)
 return img
if __name__=='__main__':
 init();d=charts()
 indices(d)
 pages=[int(x) for x in sys.argv[1:] if x.isdigit()]or [int(v)for v in np.unique(d['page'])]
 light=Sun(World()) if any(not (STORE/f'rays_{pg:02d}.npy').exists() for pg in pages)or '--trace'in sys.argv else None
 for pg in pages:
  field=radiance(light,d,pg)
  if '--field' not in sys.argv:color(d,pg,field)
  del field
  gc.collect()

