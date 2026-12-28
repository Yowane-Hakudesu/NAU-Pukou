"""Local reflection probes, water outlines and surface styles for the Source port.
The same original ENU triangles drive both the mesh and the live reflection pass."""
from model_materials import *
import hydro
import shapely as shp
def water_id(center):
 x,y,z=center
 rows=water_rows()
 return min(range(len(rows)),key=lambda j:(rows[j][2]-z)**2*2.+(rows[j][0]-x)**2+(rows[j][1]-y)**2)
@lru_cache(None)
def water_rows():
 data=json.loads((NAV/'lakes.json').read_text(encoding='utf8'))
 q=[[*np.asarray(r['shore']).mean(0),r['z']]for r in data]
 return np.array(q+[[26.37,-23.7,5.914],[-221.23,476.14,20.727],[-178.966,435.01,17.435],[341.81,-337.41,.518],[-64.43,421.43,7.194]],'f')
def types(j):
 return 'glass'if j in [22,23,25,26]else 'tile'if j==24 else 'brook'if j in [17,21]else 'lily'if j in [18,3,5,13,14]else 'forest' if j in [2,6,7,8,19,20]else 'lake'
def scale(j):return {'glass':3.7,'tile':5.12,'brook':5.8,'lily':5.6,'forest':7.8,'lake':9.4}[types(j)]
def stylename(j):return 'basin_%02d'%j
def classify(T,K,N,UV,M,names):
 keep=WET[K]
 if not keep.any():return
 j=water_id(T[keep].mean((0,1)))
 if j==0:return
 M[keep]=names.index('lake')
 face=keep&(N[:,2]>.81)
 n=stylename(j)
 M[face]=names.index(n)
 UV[face]=T[face,:,:2]/scale(j)
def water_data():
 seen=[]
 for o,T,K,U in World().structural():
  wet=WET[K]
  if not wet.any():continue
  T=T[wet]
  j=water_id(T.mean((0,1)))
  if j==0:continue
  assert j not in seen,(j,o['name'])
  seen.append(j)
  normal,A=raw_norm(T)
  top=T[(normal[:,2]>.81)&(A>1.e-6)]
  z=float(top[:,:,2].mean())
  assert np.ptp(top[:,:,2])<.006,(o['name'],z)
  if (np.abs(top[:,:,:2]-ORIENT[:2]).max()>R/HU-.35):
   geom=shp.union_all(shp.polygons(top[:,:,:2]))
   reg=geom.intersection(shp.box(E0-R/HU+.5,N0-R/HU+.5,E0+R/HU-.5,N0+R/HU-.5))
   if reg.area<1.:continue
   pieces=shp.constrained_delaunay_triangles(reg)
   xy=np.array([shp.get_coordinates(shp.orient_polygons(p))[:3]for p in pieces.geoms],'f')
  else:xy=top[:,:,:2]
  # The main loop works in 16 HU / m, as do clips and player movement.
  yield j,o['name'],xy,z
 assert set(seen)==set(range(1,27)),set(range(1,27))-set(seen)
def export():
 data=['-- Authored water triangles and map-camera visibility hints.\nreturn {']
 items=[]
 for j,name,xy,z in water_data():
  tri=xy.reshape(-1,2)
  low=tri.min(0);high=tri.max(0)
  xyHU=(xy-ORIENT[:2])*HU
  pts,idx=np.unique(np.round(xyHU.reshape(-1,2),3),return_inverse=True,axis=0)
  ix=idx.ravel()+1
  box=vec(((np.r_[low,high]-np.tile(ORIENT[:2],2))*HU)).replace(' ',',')
  coord=','.join(f'{x:g},{y:g}' for x,y in pts)
  faces=','.join(str(int(v))for v in ix)
  data.append(f'[{j}]={{id={j},z={z*HU:.3f},span={scale(j)*HU:.2f},kind="{types(j)}",box={{{box}}},points={{{coord}}},tris={{{faces}}}}},')
  hull=shp.union_all(shp.polygons(xy))
  region=max(shp.get_parts(hull),key=lambda p:p.area)
  pole=shp.get_coordinates(shp.maximum_inscribed_circle(region,tolerance=.15))[0].tolist()
  items.append(dict(id=j,name=name,style=types(j),z=z,pole=pole,box=np.r_[low,high].tolist(),area=round(float(hull.area),2)))
 data.append('}')
 p=GAME/'lua'/'nau_pukou';p.mkdir(exist_ok=True)
 (p/'water_data.lua').write_text('\n'.join(data)+'\n',encoding='ascii')
 (DEV/'probe_layout.json').write_text(json.dumps(sorted(items,key=lambda v:v['id']),ensure_ascii=False,indent=1),encoding='utf8')
 print('Secondary waves',len(items),'map data size',(p/'water_data.lua').stat().st_size)
def variants():
 # Three reproducible wave spectra. Use smaller amplitude on sheltered ponds.
 a=np.array(list(hydro.waves(256)))
 for name,f,frames in [('mirror',.211,60),('shelter',.620,72)]:
  imgs=[]
  for i in range(frames):
   u=i*len(a)/frames
   normal=a[int(u)].astype('f')*(1.-u%1)+a[int(u+1)%len(a)].astype('f')*(u%1)
   xy=(normal[:,:,:2]-127.5)*f
   z=np.sqrt(np.maximum(.001,127.5**2-(xy*xy).sum(-1,keepdims=True)))
   n=np.clip(np.rint(np.dstack([xy,z])+127.5),0,255).astype('B')
   imgs.append(n)
  hydro.vtf_stream(TEXTURES/('rip_'+name),imgs)
def waveset(j):
 t=types(j)
 return ('rip_mirror',60,11.)if t=='glass'else ('rip_shelter',72,15.5)if t in ['tile','lily','forest']else ('rz_norm',90,20.)
def settings(j):
 a=types(j)
 # refraction strength, mirror distortion, transmitted tint, reflection tint, medium
 return {
 'glass':(.009,.015,'[.73 .85 .8]','[.704 .755 .792]','{32 74 75}'),
 'tile':(.013,.019,'[.67 .86 .78]','[.638 .722 .73]','{42 100 103}'),
 'brook':(.017,.026,'[.51 .74 .68]','[.553 .618 .674]','{31 76 76}'),
 'lily':(.016,.023,'[.54 .74 .59]','[.54 .613 .614]','{39 85 63}'),
 'forest':(.018,.023,'[.50 .71 .6]','[.555 .633 .65]','{32 75 68}'),
 'lake':(.017,.024,'[.50 .73 .72]','[.516 .6 .665]','{29 79 83}')}[a]
def write_materials():
 for j in range(1,27):
  nt,frames,speed=waveset(j)
  anim=hydro.anim.replace(f'"{hydro.RATE}"',f'"{speed}"')
  amount,reflect,tint,shine,medium=settings(j)
  env=f'pool_{j:02d}' if (TEXTURES/f'pool_{j:02d}.vtf').exists()else 'scene_'+str(6 if j==18 else 7 if j in (23,24,26)else 2 if j in (3,4,17)else 4 if j in (5,6,7,8)else 0)
  options={'$normalmap':'nau/'+nt,'$bumpframe':0,'$surfaceprop':'water','$model':1,'$nocull':1,
    '$refractamount':amount,'$refracttint':tint,'$envmap':'nau/'+env,
    '$envmaptint':'[.30 .352 .374]'if j>=22 else '[.214 .274 .312]','$envmapsaturation':'[.79 .85 .86]',
    '$bluramount':0,'$fadeoutonsilhouette':0,'$translucent':1}
  vmt(TEXTURES/stylename(j),'Refract',options,anim)
  # A named render target is bound by the client only while looking at this level.
  opts={'$normalmap':'nau/'+nt,'$bumpframe':0,'$surfaceprop':'water','$abovewater':'1',
   '$fogenable':1,'$fogstart':'0','$fogend':47 if j>=22 else 30,'$fogcolor':medium,'$forceexpensive':1,
   '$reflecttexture':'_rt_WaterReflection','$refracttexture':'_rt_WaterRefraction',
   '$refractamount':amount,'$reflectamount':reflect,'$refracttint':tint,'$reflecttint':shine}
  vmt(TEXTURES/f'level_{types(j)}','Water',opts,anim)
if __name__=='__main__':
 init()
 if '--data' in sys.argv:export()
 if '--waves'in sys.argv:variants()
 write_materials()

