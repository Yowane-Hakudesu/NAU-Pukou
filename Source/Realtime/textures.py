"""Linear PBR lookup tables, BC7 mip chains and HDR panorama assets.
Use a single array pair for all tiled surfaces. No atlas bleed at UV seams.
"""
from campus_io import *
import cv2 as cv
import ispc_texcomp as enc
from functools import lru_cache
cv.setNumThreads(1)
TILES=list(SPEC)
WINDOW_GLOW={'RoomGrey':.79,'RoomWarm':1.,'RoomPale':.69,'RoomBlue':.67,'RoomDark':0.,'CityWindow':.32,'Glass':.4,'Window':.64}
def tables():
 a=np.zeros((4,SLOTS,4),'<f4')
 for i,k in enumerate(KEYS):
  al,r,m=palette.get(k,(COLORS[k],.63,0))
  e,day,nt=glow.get(k,('000000',0,0))
  layer=TILES.index(k) if k in SPEC else -1
  bump=.42 if k in ('Deyi','Council','Academy','IvoryRoof','PearlFloor') else .67
  if k in ('Grass','Clover','MossPaver','Paver','Road','Bark','Granite'):bump=.89
  a[0,i]=[*lin(al),layer]
  a[1,i]=[r,m,flag(k),PANES.get(k,1.0)]
  a[2,i]=[*lin(e),day]
  a[3,i]=[nt,bump,WINDOW_GLOW.get(k,-1.),{'ZzRed':1.,'ZzBlue':-1.,'Flag':2.,'PetalGold':2.,'Snow':3.,'Deck':4.,'Boulder':5.,'ZzWhite':6.,'ZzLove':7.,'ZzInk':8.}.get(k,0.)]
 a.tofile(OUT/'lookup.bin')
 put_data('palette.json',dict(keys=KEYS,tiles=TILES))
 for name in ('ZzBlue.jpg','ZzRed.jpg'):
  shutil.copyfile(TEX/'Seals'/name,OUT/name)
 shutil.copyfile(TEX/'Glass'/'Opening_LightData_2K.png',OUT/'openings.png')
 shutil.copyfile(TEX/'Site'/'Regional_Colour_4K.png',OUT/'hills.png')
@lru_cache
def setting(quality):
 return enc.BC7EncSettings.from_profile(quality)
def chain(rgba,srgb,quality='alpha_veryfast'):
 n=len(rgba)
 r=[]
 assert rgba.shape==(n,n,4)
 while n>=1:
  M=max(4,n)
  # 1x1 and 2x2 mipmaps still consume one 16-byte compressed block.
  a=rgba if n>=4 else np.tile(rgba,(4//n,4//n,1))
  b=enc.compress_blocks_bc7(enc.RGBASurface(a.tobytes(),M,M),setting(quality))
  assert len(b)==M*M
  r.append(b)
  if n==1:break
  n//=2
  if srgb:
   # RMS approximation to a gamma-correct box filter.
   f=rgba.astype('f')*(1/255)
   f[:,:,:3]*=f[:,:,:3]
   f=cv.resize(f,(n,n),interpolation=cv.INTER_AREA)
   np.sqrt(f[:,:,:3],out=f[:,:,:3])
   rgba=(f*255+.5).astype('u1')
  else:
   rgba=cv.resize(rgba,(n,n),interpolation=cv.INTER_AREA)
 return b''.join(r)
def layer(k,N):
 def read(s):
  p=TEX/k/(k+'_'+s+'.png')
  a=cv.imread(str(p),cv.IMREAD_COLOR)
  assert a is not None,p
  if len(a)!=N:a=cv.resize(a,(N,N),interpolation=cv.INTER_AREA)
  return a[:,:,::-1]
 base=read('BaseColor');orm=read('ORM');normal=read('NormalGL')
 a=np.dstack((base,orm[:,:,0]))
 b=np.dstack((normal[:,:,:2],orm[:,:,1:]))
 return chain(a,True),chain(b,False)
def arrays(N):
 import concurrent.futures as cf
 begin=time.monotonic()
 path=OUT/('surface%d.bc7'%N);temp=path.with_suffix('.work')
 with temp.open('wb') as f,cf.ThreadPoolExecutor(max_workers=2) as pool:
  for i,(a,b) in enumerate(pool.map(lambda k:layer(k,N),TILES,buffersize=3)):
   if i==0:f.write(struct.pack('<IIII',N,len(TILES),len(a),len(b)))
   f.write(a);f.write(b)
   print(i+1,TILES[i],round(time.monotonic()-begin,2),'s',flush=True)
 temp.replace(path)
if __name__=='__main__':
 tables()
 for size in sys.argv[1:]:arrays(int(size))

