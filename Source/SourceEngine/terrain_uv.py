"""Bake the same roads, court lines and graded slopes into native Source tiles.
Sunlight is projected from southeast through campus solids and plant crowns.
"""
from mesh_data import *
from valve_texture import vtf,vmt,rgb
from foliage_lod import canopy
import gc
D=(1.258,-.19)
SIDE=R*2/HU
LEFT,TOP=E0-SIDE*.5,N0+SIDE*.5
SUNSIDE=SIDE+104.
SUNLEFT,SUNTOP=LEFT-52,TOP+52
FILE=DEV/'sun.npy'
@lru_cache(None)
def overhead():
 return np.load(FILE,mmap_mode='r')
def sun_height(x,y):
 depth=overhead();d=len(depth)/SUNSIDE
 i=np.clip(((x-SUNLEFT)*d).astype('i'),0,len(depth)-1)
 j=np.clip(((SUNTOP-y)*d).astype('i'),0,len(depth)-1)
 return depth[j,i]
def shadow_value(T):
 x,y,z=T.transpose(2,0,1) if T.ndim==3 else T.T
 q=sun_height(x-D[0]*z,y-D[1]*z)-z
 return np.clip((q-.33)*1.47,0.,1.)
def bake_shadow(size=7168):
 scene=World()
 dims=(size,size)
 print('Preparing campus shadow map',dims,flush=True)
 Z=np.full(dims,-100.,'f')
 mul=size/SUNSIDE
 def apply(T):draw(T,None,Z,None,SUNLEFT,SUNTOP,mul,*D)
 for o,T,K,U in scene.structural():
  if '主水面'in o['name']or len(T)<450:continue
  apply(T)
 print('  solids',flush=True)
 for k,items in scene.ids.items():
  if k.startswith(('tree_','crown','wood','ridge','avenue','conifer','orchard','willow','garden','palm','fan_palm','brush','topiary','shrub','taxodium')):
   _,P,_,F,_,c=next(canopy(k,scene.proto.get(k),scene.a,True))
   P=P[:,[0,2,1]];P[:,1]*=-1
   T=P[F]
  elif k.startswith(('context','district','streetpole','pathpole','bench','bin','nauPole','walkPole','campusvan','hoops')):
   T,K,_=scene.base(k)
  elif k.startswith('car')and len(items):
   # Body proxy used solely to soften car shadows.
   V=np.array([[-2.06,-.86,.56],[2.06,-.86,.56],[2.06,.86,.56],[-2.06,.86,.56],[-1.37,-.68,1.39],[1.13,-.68,1.39],[1.13,.68,1.39],[-1.37,.68,1.39]],'f')
   T=V[[[0,1,2],[2,3,0],[4,5,6],[6,7,4],[0,1,5],[5,4,0],[1,2,5],[2,6,5],[2,3,6],[6,3,7],[3,0,7],[7,0,4]]]
  else:continue
  for p in items:
   if scene.around(p):apply(scene.transform(T,p))
 np.save(FILE,Z)
 print('  sun',np.round(Z.min(),2),np.round(Z.max(),2),flush=True)
def pbrbase(name):
 file=ROOT/'Textures'/name/(name+'_BaseColor.png')
 return Image.open(file).convert('RGB')
def make_tileset(res,tile_rez):
 fields={'Grass','Clover','Paver','Road','Track','Granite','Deck','WetSlate','Concrete','MossPaver','Portal','MusicStone','Bark','CourtRed','Pitch1','Tarmac','RoadGrey','StoneBorder','Edge','Dirt','Earth','Line','Marking','Soil'}
 bases={'Backdrop':'Grass','GrassDry':'Grass','Earth':'Grass','Pitch0':'Grass','Pitch1':'Grass','Shore':'Road','Soil':'Grass','Tarmac':'Road','RoadGrey':'Road','StoneBorder':'Concrete','Edge':'Concrete','Dirt':'Grass','CourtRed':'Track','CourtGreen':'Track','CourtBlue':'Track','CourtGrey':'Track'}
 shade={'Grass':(.955,1.,.958),'Clover':(.946,1.,.968),'Road':(1.14,1.14,1.15),'Track':(1.05,1.05,1.05),'Paver':(1.03,1.03,1.03)}
 gain=np.full(len(KEYS),float(res/7.0),'f')
 tex=np.empty((len(KEYS),res,res,3),'B')
 for i,k in enumerate(KEYS):
  orig=bases.get(k,k)
  if orig in SPEC and orig in fields:
   metres=SPEC[orig]['metres']
   if orig in ['Clover','Grass']:metres=8.7
   a=np.array(pbrbase(orig).resize((res,res),Image.Resampling.LANCZOS),dtype='f')
   if k!=orig:
    a=np.asarray(rgb(k))*np.clip(1.+(a.mean(axis=2,keepdims=True)-a.mean())*.004,.71,1.36)
   gain[i]=res/metres
   tex[i]=np.clip(a*np.array(shade.get(k,(1.,1.,1.))),0,255)
  else:tex[i]=rgb(k)
 return tex,gain
def bake_tile(a,b,r,tex,gain,soft=True):
 # 4 by 4 tiles numbered from the southwest; two-pixel overscan for filtering.
 u=SIDE*.25
 s=r/u
 clip=4;res=r+2*clip
 x0=LEFT+a*u-clip/s;y1=TOP-(3-b)*u+clip/s
 z=np.full((res,res),-99.,'f');M=np.full(z.shape,KEYS.index('Grass'),'u2')
 draw_grounds(z,M,x0,y1,s)
 assert np.sum(z<-50)<z.size*.001,(a,b,np.sum(z<-50))
 light=np.full(z.shape,255,'B')
 enhanced=os.getenv('NAU_GROUND_SKY') is not None
 if not enhanced:
  sky=overhead()
  lib().shades(ptr(z),res,res,x0,y1,s,ptr(sky),len(sky),SUNLEFT,SUNTOP,len(sky)/SUNSIDE,*D,ptr(light))
  cv2.GaussianBlur(light,(0,0),max(.67,.205*s),dst=light)
 # One reproducible field per frequency, sampled in absolute tile coordinates.
 # The noise lattice uses common vertices on the boundaries.
 tone=np.full(z.shape,128,'B')
 rng=np.random.default_rng(3331)
 for grid,am in ((24,13),(142,7),(515,4)):
  noise=np.clip(rng.normal(128,am,(4*grid+1,4*grid+1)),0,255).astype('B')
  noise=noise[(3-b)*grid:(4-b)*grid+1,a*grid:(a+1)*grid+1]
  fade=np.linspace((-clip+.5)*grid/r,(res-clip-.5)*grid/r,res,dtype='f')
  pts=np.meshgrid(fade,fade)
  band=cv2.remap(noise,*pts,interpolation=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
  cv2.addWeighted(tone,1.,band,1.,-128,dst=tone)
  del pts,band
 del rng
 # Neutralize colour shifts in the school markings and court lines.
 neutral=np.array([k not in ('Clover','Grass','Backdrop','Shore','Tarmac','Road','GrassDry','Soil','Earth','Pitch0','Pitch1')for k in KEYS])
 tone[neutral[M]]=128
 out=np.empty((res,res,3),'B')
 lib().groundtex(res,res,ptr(z),ptr(M),ptr(tex),tex.shape[1],ptr(gain),ptr(out),x0,y1,s,ptr(light),ptr(tone))
 del z,M,light
 if enhanced:
  from softground import grade
  grade(out,tone,a,b,clip)
 name=f'ground{a}{b}'
 img=Image.fromarray(out[clip:-clip,clip:-clip])
 vtf(TEXTURES/name,img,clamp=True)
 ground_material(name)
 return img.resize((512,512),Image.Resampling.LANCZOS)
def ground_material(name):
 vmt(TEXTURES/name,'LightmappedGeneric',{'$basetexture':'nau/'+name,'$detail':'nau/grain','$detailscale':'63','$detailblendfactor':'.732','$detailblendmode':'0','$surfaceprop':'grass'})
def grain():
 r=np.random.default_rng(172)
 # Keep the same details at every terrain tile boundary. 444 m per atlas tile.
 side=1024
 mix=r.normal(128,11,(side,side))
 for key,mag in [('Road',38.),('Concrete',21.)]:
  slate=np.array(pbrbase(key).resize((side,side),Image.Resampling.LANCZOS).convert('L'),'f')
  fine=slate-cv2.GaussianBlur(slate,(0,0),6.)
  mix+=fine*(mag/max(.01,fine.std()))
 for size,power in [(67,10),(251,10),(500,13)]:
  a=r.normal(0,power,(size,size)).astype('f')
  mix+=cv2.resize(a,(side,side),interpolation=cv2.INTER_LINEAR)
 vtf(TEXTURES/'grain',Image.fromarray(np.clip(mix,17,235).astype('B')).convert('RGB'),compression=False)
def renew():
 grain()
 for a in range(4):
  for b in range(4):ground_material('ground%d%d'%(a,b))
def paint(size=1024):
 cv2.setNumThreads(3)
 grain();tex,gain=make_tileset(128,size)
 mosaic=Image.new('RGB',(2048,2048))
 for b in range(3,-1,-1):
  for a in range(4):
   t=time.monotonic();tile=bake_tile(a,b,size,tex,gain)
   mosaic.paste(tile,(a*512,(3-b)*512))
   print('tile',a,b,round(time.monotonic()-t,2),flush=True)
   gc.collect()
 mosaic.save(DEV/'mosaic.jpg',quality=94)
if __name__=='__main__':
 init()
 if '--shadow'in sys.argv:bake_shadow()
 if '--paint'in sys.argv:paint(int(os.getenv('TEXSIDE','1024')))

