"""Portable glTF 2.0 writer for NAU.
No proprietary packages or a Blender session required to convert the mesh cache.
Positions and normals use the positive-determinant rotation (x,y,z) -> (x,z,-y).
A glTF texture's coordinate origin is upper left; UVs flip once, normal maps stay GL.
"""
from pathlib import Path
import numpy as np,math,struct,json,io,tempfile,shutil,os
import mapbox_earcut as ear
from nau_io import SRC,ROOT,Archive
from palette import palette,glow
from functools import lru_cache
TX=ROOT/'Textures'
SPEC=json.loads((TX/'materials.json').read_text(encoding='utf8'))
GLASS={'Glass','Window','RoomGrey','RoomPale','RoomBlue','RoomDark','RoomWarm','CityWindow'}
WATER={'Water':('34616b',.139,.18),'Pond':('39564b',.19,.136),'WaterStill':('25413b',.11,.18)}
palette.update(WATER)
palette.update({'TreeLite':('ffffff',.739,.0),'SeasonLite':('f2f0e6',.674,.0)})
def lin(a):
 v=bytes.fromhex(a) if isinstance(a,str) else a
 return [float(c/3294.6 if c<10.317 else ((c/255+.055)/1.055)**2.4) for c in v]
def convert(p):
 return np.stack([p[...,0],p[...,2],-p[...,1]],axis=-1)
def quat(z,x=0.,y=0.):
 # Rotate in Blender XYZ order, then change basis.
 cx,sx,cy,sy,cz,sz=math.cos(x*.5),math.sin(x*.5),math.cos(y*.5),math.sin(y*.5),math.cos(z*.5),math.sin(z*.5)
 return [sx*cy*cz-cx*sy*sz,cx*cy*sz-sx*sy*cz,-cx*sy*cz-sx*cy*sz,cx*cy*cz+sx*sy*sz]
def transform(x,y,z,a=0.,scale=(1.,1.,1.),tilt=(0.,0.)):
 kv={}
 if x or y or z:kv['translation']=[x,z,-y]
 if abs(a)>1e-7 or any(abs(r)>1e-7 for r in tilt):kv['rotation']=quat(a,*tilt)
 if any(abs(v-1)>1e-6 for v in scale):kv['scale']=[scale[0],scale[2],scale[1]]
 return kv
def normalise(x):
 d=np.linalg.norm(x,axis=1)
 dead=d<1.e-16
 x/=np.maximum(d,1.e-16)[:,None]
 x[dead]=[0,1,0]
 return x
def accum(T,F,n):
 ind=T.reshape(-1)
 return np.column_stack([np.bincount(ind,np.repeat(s,3),minlength=n)for s in F.T]).astype('f')
def smooth_normal(pts,tri):
 p=pts[tri]
 face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 return normalise(accum(tri,face,len(pts)))
def tangents(P,N,T,U):
 # Vertex direction, orthogonalized to the shading normal. Keep a consistent
 # handedness at the UV seams. Fallback for singular UVs on caps or thin trims.
 p=P[T];u=U[T]
 e=p[:,1]-p[:,0];f=p[:,2]-p[:,0]
 s1,t1=(u[:,1]-u[:,0]).T;s2,t2=(u[:,2]-u[:,0]).T
 denom=s1*t2-s2*t1
 inv=np.zeros_like(denom)
 np.divide(1.,denom,where=np.abs(denom)>1e-13,out=inv)
 A=accum(T,(t2[:,None]*e-t1[:,None]*f)*inv[:,None],len(P))
 B=accum(T,(s1[:,None]*f-s2[:,None]*e)*inv[:,None],len(P))
 a=np.cross(N,A)
 a=np.cross(a,N)
 bad=(np.linalg.norm(a,axis=1)<1.e-9)
 if bad.any():
  q=N[bad].copy();t=q*0;t[:,2]=1.;t[abs(q[:,2])>.95]=[1,0,0]
  a[bad]=np.cross(q,t)
 normalise(a)
 sign=np.where(np.sum(np.cross(N,a)*B,axis=1)<0,-1.,1.).astype('f')
 return np.column_stack((a,sign))
def tri_map(P,L,I):
 """Return triangles indexing CORNERS, with an original face ID per triangle."""
 if L.max()==3:
  return np.arange(len(I),dtype='i').reshape(-1,3),np.arange(len(L),dtype='i')
 first=np.cumsum(L,dtype='i')-L
 chunks=[];ids=[]
 for m,ix in ((3,[[0,1,2]]),(4,[[0,1,2],[0,2,3]])):
  j=np.where(L==m)[0]
  if len(j):
   chunks.append((first[j,None,None]+np.asarray(ix,dtype='i')[None,:,:]).reshape(-1,3));ids.append(np.repeat(j,len(ix)).astype('i'))
 for j in np.flatnonzero(L>4):
  k=first[j];n=int(L[j]);q=P[I[k:k+n]].astype('d')
  v=q-q[0];cp=np.cross(v,np.roll(v,-1,axis=0)).sum(axis=0);axis=int(np.argmax(abs(cp)))
  if np.linalg.norm(cp)<1.e-11:continue
  pts=v[:,[(axis+1)%3,(axis+2)%3]]
  tris=ear.triangulate_float64(np.ascontiguousarray(pts),np.asarray([n],'u4')).reshape(-1,3).astype('i')
  if not len(tris):continue
  if cp[axis]<0:tris=tris[:,::-1]
  chunks.append(tris+k);ids.append(np.full(len(tris),j,'i'))
 if not chunks:return np.empty((0,3),'i'),np.empty(0,'i')
 return np.vstack(chunks),np.concatenate(ids)
def faces(a,h,duplex=False):
 v,L,I,mi,U=a.mesh(h)
 T,fi=tri_map(v,L,I)
 if not len(fi):return
 mlist=mi[fi]
 # Reject zero-area faces, which otherwise yield invalid frame vectors.
 R=v[I[T]]
 cross=np.cross(R[:,1]-R[:,0],R[:,2]-R[:,0])
 norm=np.linalg.norm(cross,axis=1);ok=norm>1e-10
 del R
 if not np.all(ok):T,mlist,fi,cross,norm=T[ok],mlist[ok],fi[ok],cross[ok],norm[ok]
 if not len(T):return
 if h['smooth']:
  flat=False;normals=normalise(accum(I[T],cross,len(v)))
 else:
  flat=True
  normals=np.column_stack([np.bincount(fi,c,minlength=len(L)) for c in cross.T]).astype('f')
  normalise(normals)
 del cross,norm
 for j,mat in enumerate(h['mats']):
  ids=np.flatnonzero(mlist==j)
  if not len(ids):continue
  draw=T[ids]
  # A hard face reuses its four UV corners; smooth data reuses vertex IDs
  # wherever the seam permits it. The terrain uses continuous XY splats.
  terrain=h['group'] in ('back','site') and len(L)>180000
  smooth=h['smooth']
  uv=mat in SPEC or mat in GLASS or mat in ('Backdrop','ZzRed','ZzBlue')
  if smooth and (terrain or not uv):
   vid,s=np.unique(I[draw].ravel(),return_inverse=True)
   p=v[vid];n=normals[vid];u=p[:,:2].copy() if uv else None
  else:
   loops,ix,s=np.unique(draw.ravel(),return_index=True,return_inverse=True)
   vid=I[loops];p=v[vid];n=normals[vid] if smooth else normals[fi[ids[ix//3]]]
   u=U[loops].copy()if uv else None
  if uv:
   if mat=='Backdrop':u=p[:,:2]/8192.+.5
   elif mat in SPEC:u/=float(SPEC[mat]['metres'])
   u[:,1]=1.-u[:,1]
  s=s.astype('i').reshape(-1,3)
  if duplex and h['name'].startswith('南门 · 三旗台') and mat=='PetalGold':
   p2=p.copy();p2[:,1]+=.032
   p,n,s=np.vstack((p,p2)),np.vstack((n,-n)),np.vstack((s,s[:,::-1]+len(p)))
   if u is not None:u=np.vstack((u,u))
  yield mat,convert(p),convert(n),s,u,None
def artwork(label,v,t):
 """Single ink face of a letter sign. Keep the full relief in the .blend."""
 a=math.radians(label['a']);fwd=np.array([math.sin(a),-math.cos(a),0.])
 uv=v[t];norm=np.cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0])
 ln=np.linalg.norm(norm,axis=1);use=(norm@fwd>.9985*ln)&(ln>1e-10)
 if not np.any(use):return
 idx,ix=np.unique(t[use].ravel(),return_inverse=True)
 yield label['mat'],convert(v[idx]),np.tile(convert(fwd).astype('f'),(len(idx),1)),ix.astype('i').reshape(-1,3),None,None
@lru_cache(12)
def encode(kind,side):
 """Convert a copy of a generated texture to portable glTF channels.
 Side 0 uses original PBR files at native resolution in the standalone GLB.
 """
 import cv2 as cv
 cv.setNumThreads(1)
 if kind in ('ZzRed','ZzBlue'):return (TX/'Seals'/(kind+'.jpg')).read_bytes(),'image/jpeg'
 if kind=='BehindGlass':
  path=TX/'Glass'/'Opening_LightData_2K.png'
 elif kind=='Backdrop':path=TX/'Site'/'Regional_Colour_4K.png'
 else:path=TX/kind.split('_',1)[0]/(kind+'.png')
 if not side and kind!='BehindGlass':return path.read_bytes(),'image/png'
 raw=cv.imdecode(np.fromfile(path,dtype='u1'),cv.IMREAD_COLOR)
 assert raw is not None,kind
 N=(max(side,2048) if kind=='Backdrop' else max(side,1024) if kind=='BehindGlass' else side)
 N=min(max(1,N),len(raw))
 if len(raw)>N:raw=cv.resize(raw,(N,N),interpolation=cv.INTER_AREA)
 if kind in ('ZzRed','ZzBlue'):return (TX/'Seals'/(kind+'.jpg')).read_bytes(),'image/jpeg'
 if kind=='BehindGlass':
  light=raw.astype('f')/255.
  shade=.18+.82*(.49*1.48*light[:,:,0]+.51*1.84*light[:,:,2])
  raw=np.uint8(np.clip(shade,0.,1.)**(1/2.2)*255+.5)
 if kind.endswith('_NormalGL'):
  a=raw.astype('f')/127.5-1.;a/=np.maximum(.1,np.linalg.norm(a,axis=-1)[:,:,None])
  raw=np.uint8(np.clip((a+1.)*127.5+.5,0,255))
  # Lossless to avoid chroma sub-sampling on normal and metallic data.
 if kind.endswith(('_NormalGL','_ORM')):
  return cv.imencode('.png',raw,[cv.IMWRITE_PNG_COMPRESSION,4])[1].tobytes(),'image/png'
 return cv.imencode('.jpg',raw,[cv.IMWRITE_JPEG_QUALITY,92])[1].tobytes(),'image/jpeg'

def add(list_,item):
 n=len(list_);list_.append(item);return n
class GLB:
 def __init__(self,title,tex=1024):
  self.out=tempfile.TemporaryFile()
  self.tex=int(tex);self.title=title
  self.mat={};self.images={};self.instanced=False;self.tags={};self.proto={}
  self.g=dict(asset=dict(version='2.0',generator='NAU Pukou · metric exporter',
    copyright='Campus reconstruction, OSM contributors (context), Copernicus DEM and Poly Haven. See source register.'),
    scenes=[dict(name=title,nodes=[])],scene=0,
    materials=[],meshes=[],nodes=[],accessors=[],bufferViews=[],textures=[],images=[])
  self.count=self.vertices=self.displayed=0
  self.stats=[]
 def align(self):
  d=(-self.out.tell())%4
  if d:self.out.write(bytes(d))
 def view(self,b,target=None):
  self.align();i=self.out.tell();self.out.write(b)
  desc=dict(buffer=0,byteOffset=i,byteLength=self.out.tell()-i)
  if target:desc['target']=target
  return add(self.g['bufferViews'],desc)
 def attribute(self,a,idx=False,pos=False,gpu=False,norm=False):
  ar=np.ascontiguousarray(a)
  if ar.dtype not in ('u1','u2','u4','f4'):ar=ar.astype('<f4')
  assert ar.size and (ar.dtype!=np.float32 or np.isfinite(ar).all())
  code={'f4':5126,'u1':5121,'u4':5125,'u2':5123}[ar.dtype.str[-2:]]
  kind='SCALAR' if ar.ndim==1 else 'VEC'+str(ar.shape[1])
  v=self.view(memoryview(ar).cast('B'),None if gpu else 34963 if idx else 34962)
  desc=dict(bufferView=v,componentType=code,count=len(ar),type=kind)
  if norm:desc['normalized']=True
  if pos:
   desc.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
  return add(self.g['accessors'],desc)
 def image(self,key):
  if key in self.images:return self.images[key]
  blob,mime=encode(key,self.tex)
  i=add(self.g['images'],dict(name=key,bufferView=self.view(blob),mimeType=mime))
  self.images[key]=add(self.g['textures'],dict(source=i,name=key))
  return self.images[key]
 def material(self,key):
  if key in self.mat:return self.mat[key]
  p={};m=dict(name=key,pbrMetallicRoughness=p,doubleSided=True,extras={'key':key})
  if key in SPEC:
   mt=SPEC[key]
   p.update(baseColorTexture=dict(index=self.image(key+'_BaseColor')),metallicRoughnessTexture=dict(index=self.image(key+'_ORM')))
   m.update(occlusionTexture=dict(index=p['metallicRoughnessTexture']['index'],strength=.36),normalTexture=dict(index=self.image(key+'_NormalGL'),scale=.44 if key in ('Academy','Slate','Deyi') else .71))
   m['extras'].update(tile_m=mt['metres'],origin=mt['scan'],fullPixels=mt['pixels'])
  else:
   color,rough,metal=palette.get(key,('e6e2d5',.41,0.))
   if key not in palette and key not in glow:raise KeyError('Unknown surface '+key)
   p.update(baseColorFactor=lin(color)+[1.0],roughnessFactor=rough,metallicFactor=metal)
   if key in ('ZzRed','ZzBlue','ZzSilk'):
    m['doubleSided']=False
    if key!='ZzSilk':p['baseColorTexture']=dict(index=self.image(key))
   if key in GLASS:
    p['baseColorTexture']=dict(index=self.image('BehindGlass'))
   if key=='Backdrop':
    p.update(baseColorTexture=dict(index=self.image('Backdrop')),baseColorFactor=[.85,.86,.81,1])
   if key in ['ClearStudy','Frost','GlassClear','GlazeAtrium','GymGlass']:
    m['alphaMode']='BLEND'
    p['baseColorFactor'][3]={'ClearStudy':.164,'Frost':.62,'GlassClear':.517,'GlazeAtrium':.537,'GymGlass':.185}[key]
   if key in glow:
    gc,d,e=glow[key];m['emissiveFactor']=[min(1,c*d)for c in lin(gc)]
    m['extras']['nightEmissionLinear']=[c*e for c in lin(gc)]
  self.mat[key]=add(self.g['materials'],m);return self.mat[key]
 def primitive(self,key,P,N,T,U=None,C=None):
  if len(P)==0 or len(T)==0:return
  pm={'POSITION':self.attribute(P,pos=True),'NORMAL':self.attribute(N)}
  if U is not None:
   pm['TEXCOORD_0']=self.attribute(U)
   if key in SPEC:pm['TANGENT']=self.attribute(tangents(P,N,T,U))
  if C is not None:pm['COLOR_0']=self.attribute(C,norm=True)
  ix=self.attribute(T.astype('<u2' if len(P)<65536 else '<u4').ravel(),idx=True)
  self.count+=len(T);self.vertices+=len(P)
  return dict(attributes=pm,indices=ix,material=self.material(key))
 def mesh(self,name,iterator,meta=None):
  prim=[];start=self.count
  for d in iterator:
   m=self.primitive(*d)
   if m:prim.append(m)
  if not prim:return
  m=dict(name=name,primitives=prim)
  if meta:m['extras']=meta
  i=add(self.g['meshes'],m)
  self.stats.append(self.count-start)
  return i
 def node(self,name,mesh=None,parent=None,**kw):
  item=dict(name=name,**kw)
  if mesh is not None:
   item['mesh']=mesh
   self.displayed+=self.stats[mesh]
  i=add(self.g['nodes'],item)
  if parent is None:self.g['scenes'][0]['nodes'].append(i)
  else:self.g['nodes'][parent].setdefault('children',[]).append(i)
  return i
 def category(self,name):
  if name in self.tags:return self.tags[name]
  prefix,_,last=name.rpartition('/')
  self.tags[name]=self.node(last,parent=self.category(prefix)if prefix else None)
  return self.tags[name]
 def finish(self,path):
  self.align();size=self.out.tell()
  if not self.images:
   self.g.pop('textures');self.g.pop('images')
  self.g['buffers']=[dict(byteLength=size)]
  if self.instanced:self.g.update(extensionsUsed=['EXT_mesh_gpu_instancing'],extensionsRequired=['EXT_mesh_gpu_instancing'])
  b=json.dumps(self.g,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8');b+=b' '*((-len(b))%4)
  tmp=path.with_suffix('.glb.part')
  length=28+len(b)+size
  with tmp.open('wb')as stream:
   stream.write(struct.pack('<4sIII4s',b'glTF',2,length,len(b),b'JSON'));stream.write(b)
   stream.write(struct.pack('<I4s',size,b'BIN\x00'));self.out.seek(0)
   shutil.copyfileobj(self.out,stream,1024*1024)
  self.out.close();tmp.replace(path)
  stats=dict(file=path.name,bytes=length,vertices=self.vertices,triangles=self.count,displayed_triangles=self.displayed,nodes=len(self.g['nodes']),meshes=len(self.g['meshes']),materials=len(self.mat),textures=len(self.images),instanced=self.instanced)
  print('GLB',path.name,round(length/1048576,2),'MiB',self.count,'stored tris',self.displayed,'after instancing',flush=True)
  return stats

