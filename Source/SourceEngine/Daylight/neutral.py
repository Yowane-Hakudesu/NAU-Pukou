"""Reproject clean road, soil and court albedo. No shadows from displaced
objects or pre-expansion landmarks are included in this layer."""
from cfg import *
import terrain_uv as uv, terrain2, softground, gc
DIR=TMP/'neutral'
DIR.mkdir(exist_ok=True)
def raw(a,b,tex,gain,r=4096):
 # Same frame as the school survey, with the shallows graded from water depth.
 u=uv.SIDE*.25
 s=r/u;x0=uv.LEFT+a*u;y1=uv.TOP-(3-b)*u
 z=np.full((r,r),-99.,'f')
 m=np.full(z.shape,KEYS.index('Grass'),'u2')
 uv.draw_grounds(z,m,x0,y1,s)
 assert np.sum(z<-50)<z.size*.001
 rng=np.random.default_rng(3331)
 tone=np.full(z.shape,128,'B')
 for freq,mag in ((24,13),(142,7),(515,4)):
  random=np.clip(rng.normal(128,mag,(4*freq+1,4*freq+1)),0,255).astype('B')
  random=random[(3-b)*freq:(4-b)*freq+1,a*freq:(a+1)*freq+1]
  seq=(np.arange(r,dtype='f')+.5)*freq/r
  for i in range(0,r,256):
   sl=slice(i,i+256)
   block=cv2.remap(random,*np.meshgrid(seq,seq[sl]),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
   cv2.addWeighted(tone[sl],1.,block,1.,-128,dst=tone[sl])
 organic=np.array([k in ('Clover','Grass','Backdrop','Shore','Tarmac','Road','GrassDry','Soil','Earth','Pitch0','Pitch1')for k in KEYS])
 tone[~organic[m]]=128
 out=np.empty((r,r,3),'B')
 lit=np.full(z.shape,255,'B')
 uv.lib().groundtex(r,r,uv.ptr(z),uv.ptr(m),uv.ptr(tex),tex.shape[1],uv.ptr(gain),uv.ptr(out),x0,y1,s,uv.ptr(lit),uv.ptr(tone))
 del lit,z,tone,m
 with np.load(softground.CACHE_DIR/f'v{a}{b}.npz')as fields:
  depth=fields['depth']
 if depth.any():
  k=r/(len(depth)-32)
  mat=np.array([[k,0,-15.5*k-.5],[0,k,-15.5*k-.5]],'f')
  dep=cv2.warpAffine(depth,mat,(r,r),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  for i in range(0,r,128):
   sl=slice(i,i+128)
   if not dep[sl].any():continue
   block=out[sl].astype('f')
   d=dep[sl,:,None].astype('f')/91.5;w=np.clip(d*3.9,0,1)
   dry=block*(1.-w*.22);c=np.clip((d-.12)*.71,0,1)
   bed=(np.array([.76,.766,.62],'f')*block.mean(2,keepdims=True)*.8+np.array([8,9,14],'f'))*(1.-c*.62)+np.array([4,27,26],'f')*c
   out[sl]=np.clip(dry+w*(bed-dry)+.5,0,255).astype('B')
 return out
def atlas():
 out=DIR/'base.rgb'
 if not out.exists()or out.stat().st_size!=16384**2*3 or '--raw'in sys.argv:
  tmp=DIR/'building.rgb'
  pic=np.memmap(tmp,dtype='B',mode='w+',shape=(16384,16384,3))
  tex,gain=uv.make_tileset(128,4096)
  for a in range(4):
   for j in range(4):
    pic[j*4096:(j+1)*4096,a*4096:(a+1)*4096]=raw(a,3-j,tex,gain)
    print('Base colour',a,3-j,years(),flush=True)
  pic.flush();del pic
  tmp.replace(out)
 return np.memmap(out,dtype='B',mode='r',shape=(16384,16384,3))
def mats():
 pic=atlas()
 if '--atlas' in sys.argv:return
 co=terrain2.inverse_map()
 for row in terrain2.choices():
  name=row[-1]
  if '--only'in sys.argv and name not in sys.argv:continue
  target=DIR/(name+'.npy')
  if '--skip'in sys.argv and target.is_file():continue
  terrain2.paint(*row,pic,co,cache=DIR)
  print(name,years(),flush=True)
  gc.collect()
if __name__=='__main__':mats()
