"""Animated Source water rendered in the same coordinates as the displaced bed.
Water is compiled only on the TOP face of each closed convex volume.
"""
from build_config import *
from valve_texture import vmt,vtf,blocks
import shapely as shp
NORMAL=0x80
CUBE=0x4000
HF=4.5
FRAMES=90
RATE=FRAMES/HF
TILE=8.
def vtf_stream(path,imgs,cube=False):
 # VTF 7.2, RGB888. The mip index is outermost. v7.2 cube has spheremap at the end.
 n=len(imgs)
 h,w=imgs[0].shape[:2]
 assert min(h,w)>=16 and h==w and not (w&(w-1))
 assert not cube or n==7
 n_mips=w.bit_length()
 flag=(CUBE|4|8 if cube else NORMAL)|2
 ref=imgs[0].mean((0,1))/255.
 small=blocks(Image.fromarray(cv2.resize(imgs[0],(16,16),interpolation=cv2.INTER_AREA)))
 header=struct.pack('<4sIIIHHIHH4x3f4xfIBIBBH',b'VTF\0',7,2,80,w,h,flag,1 if cube else n,0,*ref,1.,2,n_mips,13,16,16,1)
 with Path(path).with_suffix('.vtf').open('wb')as f:
  f.write(header.ljust(80,b'\0'));f.write(small)
  for j in range(n_mips):
   size=2**j
   for img in imgs:
    q=cv2.resize(img,(size,size),interpolation=cv2.INTER_AREA)if size<w else img
    f.write(q.tobytes())
  assert f.tell()==80+len(small)+n*(4*w*w-1)
def waves(n=256):
 # Periodic elevation from a directional gravity/capillary dispersion spectrum.
 # Quantizing frequencies to cycles per loop prevents a jump between last and first frame.
 rng=np.random.default_rng(19021)
 fy,fx=np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n,indexing='ij')
 kx,ky=fx*2*np.pi/TILE,fy*2*np.pi/TILE
 k=np.maximum(.01,np.hypot(kx,ky))
 direct=(kx*.36+ky*.933)/k
 power=(np.maximum(direct,0.)**6+.016)*np.exp(-(.98/(k*.37))**2-.00011*k*k)/(k**4.06)
 seed=np.sqrt(power*.5)*(rng.normal(size=k.shape)+rng.normal(size=k.shape)*1j)
 freq=np.rint(np.sqrt(9.81*k+.000074*k**3)*HF/(2*np.pi))
 freq[k<.02]=0.
 level=0.
 for i in range(FRAMES):
  h=seed*np.exp(-2j*np.pi*freq*i/FRAMES)
  dx=np.fft.ifft2(-1j*kx*h).real
  dy=np.fft.ifft2(-1j*ky*h).real
  if not i:level=np.sqrt(np.mean(dx*dx+dy*dy))/.156
  nrm=np.stack([dx/level,dy/level,np.ones_like(dx)],axis=-1)
  nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)
  yield np.clip(np.rint(nrm*127.5+127.5),0,255).astype('B')
anim=f'''
    "Proxies"
    {{
        "AnimatedTexture"
        {{
            "animatedtexturevar" "$normalmap"
            "animatedtextureframenumvar" "$bumpframe"
            "animatedtextureframerate" "{RATE}"
        }}
    }}
'''
def sky_cube():
 # Fallback for hardware without live planar reflections.
 sides=[]
 for a in ['rt','lf','bk','ft','up','dn','up']:
  raw=(GAME/'materials'/'skybox'/('nau_lao'+a+'.vtf')).read_bytes()
  q=np.frombuffer(raw[-1024*1024*3:],dtype='B').reshape(1024,1024,3)
  sides.append(cv2.resize(q,(256,256),interpolation=cv2.INTER_AREA))
 vtf_stream(TEXTURES/'rz_cube',sides,True)
def setup():
 opts={'%compilewater':'1','%tooltexture':'nau/ripple','$normalmap':'nau/rz_norm','$surfaceprop':'water','$bumpframe':'0',
       '$refracttexture':'_rt_WaterRefraction','$refractamount':'.030','$refracttint':'[.65 .85 .81]',
       '$abovewater':'1','$fogenable':'1','$fogstart':'0','$fogend':'33','$fogcolor':'{34 83 82}',
       '$forceexpensive':'1','$cheapwaterstartdistance':'8300','$cheapwaterenddistance':'10400',
       '$reflectentities':'1','$envmap':'nau/rz_cube'}
 vmt(TEXTURES/'surface','Water',{**opts,'$reflecttexture':'_rt_WaterReflection','$reflectamount':'.027',
       '$reflecttint':'[.764 .864 .918]','$bottommaterial':'nau/subsurface'},anim)
 vmt(TEXTURES/'subsurface','Water',{**opts,'$abovewater':'0','$fogend':'144','$refractamount':'.024',
       '$reflectentities':'0','$bottommaterial':'nau/surface'},anim)
 vtf(TEXTURES/'zero',Image.new('RGBA',(16,16),(0,0,0,0)),compression=False)
 vmt(TEXTURES/'lake','UnlitGeneric',{'$basetexture':'nau/zero','$alphatest':1,'$alphatestreference':'.51','$model':1,'$nodraw':1})
def convex(geom):
 p=shp.orient_polygons(geom)
 pieces=list(shp.constrained_delaunay_triangles(p).geoms)
 def order(a):return (-a.area,tuple(a.bounds))
 while True:
  pool=sorted(pieces,key=order)
  pieces=[]
  join=0
  while pool:
   t=pool.pop()
   cand=[]
   for i,a in enumerate(pool):
    if not shp.intersects(a,t) or shp.intersection(a,t).length<1:continue
    x=shp.union(a,t)
    if x.geom_type!='Polygon' or len(x.exterior.coords)>10:continue
    hull=x.convex_hull
    if hull.area-x.area>1.e-3:continue
    cand.append((hull.area/hull.length,i,hull))
   if cand:
    _,i,t=max(cand)
    pool.pop(i);join+=1
   pieces.append(t)
  if not join:break
 assert abs(sum(t.area for t in pieces)-geom.area)<1.e-3
 for t in pieces:yield np.rint(np.asarray(shp.orient_polygons(t).exterior.coords)[:-1]).astype('i').tolist()
def basin(row,margin=.54,approx=.54):
 g=shp.Polygon(row['shore']).buffer(margin,join_style='mitre').simplify(approx)
 g=shp.transform(g,lambda v:(v-ORIENT[:2])*HU)
 g=shp.set_precision(g.intersection(shp.box(-R+16,-R+16,R-16,R-16)),1.)
 for a in shp.get_parts(g):
  if a.geom_type!='Polygon' or a.area < 24:continue
  yield from convex(a)
def volumes(m):
 rows=json.loads((NAV/'lakes.json').read_text(encoding='utf8'))
 k=TILE*HU/256
 for i,row in enumerate(rows):
  if i:continue
  surf='nau/surface'
  z=int(round(row['z']*HU))
  n=0
  for a in basin(row):
   m.solid(a,z-73,z,top=surf,uv=(f'[1 0 0 0] {k}',f'[0 -1 0 0] {k}'),lux=48)
   n+=1
  print('Water',row['name'],n,'convex hulls',flush=True)
def control(m):
 p=xyz((136,-120,8))
 m.entity('water_lod_control',p,cheapwaterstartdistance=8300,cheapwaterenddistance=10400)
if __name__=='__main__':
 init()
 if '--wave'in sys.argv or not (TEXTURES/'rz_norm.vtf').exists():vtf_stream(TEXTURES/'rz_norm',list(waves()))
 if not (TEXTURES/'rz_cube.vtf').exists():sky_cube()
 setup()

