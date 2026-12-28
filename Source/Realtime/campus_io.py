"""Offline data bridge. The final game needs neither Python nor Blender.
Convert pre-validated glTF meshes to compact Godot vertex arrays. All lengths
remain metres and all glTF rotations keep their original handedness.
"""
from pathlib import Path
import io,math,struct,os,sys,shutil,json,time,csv,mmap,gc
from collections import Counter,defaultdict
from compression import zstd
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
BASE=Path(__file__).resolve().parent
SRC=BASE.parent
ROOT=SRC.parent
OUT=ROOT/'Explorer'/'Campus'
GAME=ROOT/'Game'
NAV=GAME/'Navigation'
TEX=ROOT/'Textures'
WORK=Path(os.getenv('NAU_WORK',ROOT.parent/'NAU_Work'))
DEV=WORK/'godot-dev'
TMP=DEV/'prep'
for p in (OUT,TMP):p.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(SRC))
sys.path.insert(0,str(SRC/'SourceEngine'))
sys.path.insert(0,str(DEV/'texlib'))
from exchange import SPEC,palette,glow,GLASS,lin,normalise
from valve_texture import KEYS,COLORS
SLOTS=512
PANES={'ClearStudy':.106,'Frost':.54,'GlassClear':.305,'GlazeAtrium':.286,'GymGlass':.19}
WINDOW=set(GLASS)|{'Skyglass','Skyglass2','CityGlass','GlassDark','LobbyGold','OfficeGlass','WaveGlass','NordGlass','WallGlass','CarGlass','CarScreen','BlueGlass','DormGlass'}
WET={'Water','WaterStill','Pond'}
VEG={'Twig','Grass','Dry','Clover','Moss','VinylGreen','FernGreen','TreePaint','MossPaver','GrassDry','Vine','Lawn','Pitch0','Pitch1','Hedge','Mossy','TreeWhite','Bark'}
FOOT={'Chick','ToyTeal','BirdEye','PearlCloth','ChickWing','Beak','Orange','CatFur','EarPink','CatIris','Whisker'}
def flag(k):
 if k in PANES:return 3
 if k in WINDOW:return 1
 if k=='Backdrop':return 4
 if k in ('Grass','Clover','GrassDry','Soil','Earth','Moss','Shore','Lawn'):return 5
 if k in ('Road','Tarmac','RoadGrey','Marking'):return 6
 if k.startswith('Leaf') or k in VEG:return 7
 return 0
class Glb:
 def __init__(self,name):
  self.name=name
  self.fp=(GAME/(name+'.glb')).open('rb')
  self.map=mmap.mmap(self.fp.fileno(),0,access=mmap.ACCESS_READ)
  assert self.map[:4]==b'glTF'
  size,code=struct.unpack_from('<II',self.map,12)
  self.start=28+size
  self.doc=D=json.loads(self.map[20:20+size])
  self.nodes=D['nodes'];self.meshes=D['meshes'];self.materials=D['materials']
  self.nodes_per=defaultdict(list)
  for n in self.nodes:
   if 'mesh'in n:self.nodes_per[n['mesh']].append(n)
   elif 'children'in n:assert not any(k in n for k in ['translation','rotation','scale','matrix'])
 def read(self,idx):
  a=self.doc['accessors'][idx];b=self.doc['bufferViews'][a['bufferView']]
  dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  stride={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  assert 'byteStride' not in b
  at=self.start+b.get('byteOffset',0)+a.get('byteOffset',0)
  return np.frombuffer(self.map,dtype,a['count']*stride,at).reshape(-1,stride)
 def poses(self,idx):
  rows=[]
  for node in self.nodes_per[idx]:
   if 'extensions' in node:
    attrs=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
    t,q,s=[self.read(attrs[k]) for k in ['TRANSLATION','ROTATION','SCALE']]
   else:
    t=np.array([node.get('translation',[0,0,0])]);q=np.array([node.get('rotation',[0,0,0,1])]);s=np.array([node.get('scale',[1,1,1])])
   rows.append(np.c_[t,q,s])
  pos=np.vstack(rows)
  R=Rotation.from_quat(pos[:,3:7]).as_matrix()*pos[:,None,7:10]
  return np.concatenate((R,pos[:,:3,None]),axis=2).astype('f')
 def parts(self,idx,pose=None):
  for part in self.meshes[idx]['primitives']:
   at=part['attributes']
   P=self.read(at['POSITION']);N=self.read(at['NORMAL'])
   q=self.materials[part['material']]
   k=q['name']
   U=self.read(at['TEXCOORD_0']) if 'TEXCOORD_0'in at else np.zeros((len(P),2),'f')
   F=self.read(part['indices']).reshape(-1,3).astype('i')
   if pose is not None:
    P=P@pose[:,:3].T+pose[:,3]
    N=normalise(N@np.linalg.inv(pose[:,:3]))
   C=self.read(at['COLOR_0']) if 'COLOR_0'in at else None
   yield k,P,N,U,F,C
def put(dst,a,code):
 # PackedVector2Array, PackedVector3Array, PackedInt32Array and PackedFloat32Array.
 # Binary Variant header. The loader accepts these four basic data types only.
 raw=struct.pack('<II',code,len(a))+np.ascontiguousarray(a,dtype='<i4'if code==30 else '<f4').tobytes()
 compressed=zstd.compress(raw,level=4)
 dst.write(struct.pack('<II',len(compressed),len(raw)))
 dst.write(compressed)
def batch(arr):
 o=[];r=0
 for P,N,U,V,F in arr:
  if not len(F):continue
  o.append((P,N,U,V,F+r));r+=len(P)
 return tuple(np.concatenate(j,axis=0) if len(j)>1 else j[0] for j in zip(*o))
def cut(P,N,U,V,F):
 idx,rev=np.unique(F.ravel(),return_inverse=True)
 return P[idx],N[idx],U[idx],V[idx],rev.reshape(-1,3).astype('i')
def value(k,n,ao=1.0):
 a=np.empty((n,2),'f')
 a[:,0]=KEYS.index(k)
 a[:,1]=ao
 return a
class AssetWriter:
 def __init__(self,key):
  self.key=key;self.out=OUT/(key+'.geo')
  self.f=self.out.with_suffix('.partial').open('wb')
  self.f.write(b'NAU3')
  self.meshes=[];self.placed=[];self.faces=0;self.potential=0
  self.begin=time.monotonic()
 def mesh(self,label,m,shader='stone',distance=0,local=False,near=0,casts=True,layer=1,meta=None):
  P,N,U,V,F=m
  assert len(P)==len(N)==len(U)==len(V) and len(P)>0 and int(F.max())<len(P) and int(F.min())>=0
  assert all(np.isfinite(x).all() for x in m)
  i=len(self.meshes)
  self.meshes.append(dict(id=i,label=label,shader=shader,dist=distance,near=near,cast=casts,layer=layer,template=bool(local),meta=meta or {},faces=len(F),nv=len(P)))
  put(self.f,P,36);put(self.f,N,36);put(self.f,U,35);put(self.f,V,35)
  # Godot front faces wind clockwise. Normals are authored by Blender.
  put(self.f,F[:,[0,2,1]].ravel(),30)
  self.faces+=len(F)
  if not local:self.potential+=len(F)
  return i
 def place(self,i,name,T,distance=None,near=None):
  assert T.shape[1:]==(3,4) and np.isfinite(T).all()
  self.placed.append(dict(id=i,name=name,count=len(T),dist=distance,near=near))
  self.potential+=self.meshes[i]['faces']*len(T)
  put(self.f,T.ravel(),32)
 def done(self):
  self.f.close()
  self.out.with_suffix('.partial').replace(self.out)
  doc=dict(nau=3,units='metres',meshes=self.meshes,instances=self.placed,triangles=self.faces,potential=self.potential)
  self.out.with_suffix('.json').write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':')),encoding='utf8')
  print(self.key,len(self.meshes),'meshes',len(self.placed),'groups',self.faces,'faces',self.potential,'placed',round(self.out.stat().st_size/2**20,2),'MiB',round(time.monotonic()-self.begin,1),'s',flush=True)
def put_data(path,value):
 (OUT/path).write_text(json.dumps(value,ensure_ascii=False,separators=(',',':')),encoding='utf8')

