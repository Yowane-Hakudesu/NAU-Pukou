"""Independent glTF / CSV roundtrip, including EXT_mesh_gpu_instancing.
Decodes image payloads, checks hierarchy, geometry, UV and index ranges and
compares placement matrices with the ENU source (including vehicle tilt).
Run from any directory with Python, NumPy, Pillow and SciPy. No Blender needed.
"""
from pathlib import Path
from collections import defaultdict
import json,csv,io,mmap,struct
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
ROOT=Path(__file__).resolve().parent.parent/'Game'
M=ROOT/'Metadata'
EXT='EXT_mesh_gpu_instancing'
def unpack(f):
 magic,version,total,n,kind=struct.unpack('<4sIII4s',f[:20])
 assert magic==b'glTF' and version==2 and total==len(f) and kind==b'JSON'
 doc=json.loads(f[20:20+n])
 size,typ=struct.unpack('<I4s',f[20+n:28+n]);assert typ==b'BIN\0' and size+n+28==total
 views=doc['bufferViews']
 def offset(id):return 28+n+views[id].get('byteOffset',0)
 def acc(id):
  a=doc['accessors'][id];v=a['bufferView'];dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
  w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  x=np.ndarray((a['count'],w),dtype,buffer=f,offset=offset(v)+a.get('byteOffset',0))
  assert x.nbytes+a.get('byteOffset',0)<=views[v]['byteLength']
  assert np.isfinite(x).all()
  if 'min'in a:assert np.allclose(x.min(0),a['min']) and np.allclose(x.max(0),a['max'])
  return x
 textures=[]
 for img in doc.get('images',[]):
  view=img['bufferView'];start=offset(view)
  with Image.open(io.BytesIO(f[start:start+views[view]['byteLength']])) as image:
   image.load();textures.append(list(image.size))
 mesh=doc['meshes'];tris=[]
 for g in mesh:
  t=0
  for p in g['primitives']:
   attr=p['attributes'];V=acc(attr['POSITION'])
   for key,k in attr.items():
    if key=='POSITION':continue
    d=acc(k);assert len(d)==len(V)
    if key in ('NORMAL','TANGENT'):assert np.allclose(np.linalg.norm(d[:,:3],axis=1),1,atol=1e-4),(g['name'],key)
   fi=acc(p['indices']);assert fi.size%3==0 and fi.max()<len(V)
   t+=fi.size//3
  tris.append(t)
 nodes=doc['nodes']
 pending=list(doc['scenes'][doc['scene']]['nodes']);seen=set();drawn=0;poses=defaultdict(list);gpu=0
 while pending:
  i=pending.pop();assert i not in seen;seen.add(i)
  node=nodes[i];pending.extend(node.get('children',[]))
  if 'mesh' not in node:
   assert all(k not in node for k in ('rotation','translation','scale','matrix'))
   continue
  mi=node['mesh'];proto=mesh[mi].get('extras',{}).get('prototype')
  ext=node.get('extensions',{}).get(EXT)
  if ext:
   assert proto and EXT in doc['extensionsRequired']
   attr=ext['attributes']
   t,r,s=[acc(attr[k]) for k in ('TRANSLATION','ROTATION','SCALE')]
   assert len(t)==len(r)==len(s) and len(t)>0 and np.min(s)>0
   assert np.allclose(np.linalg.norm(r,axis=1),1,atol=1e-6)
   gpu+=len(t);drawn+=len(t)*tris[mi];poses[proto].append(np.column_stack((t,r,s)))
  else:
   drawn+=tris[mi]
   if proto:
    poses[proto].append(np.array([[*node.get('translation',[0,0,0]),*node.get('rotation',[0,0,0,1]),*node.get('scale',[1,1,1])]],float))
 assert len(seen)==len(nodes)
 return {k:np.concatenate(v) for k,v in poses.items()},dict(triangles=sum(tris),displayed_triangles=drawn,nodes=len(nodes),meshes=len(tris),textures=len(textures),placements=sum(len(a) for group in poses.values() for a in group),gpu_instances=gpu)
def transformed(a):
 b=R.from_quat(a[:,3:7]).as_matrix()*a[:,None,7:]
 return np.column_stack((a[:,:3],b.reshape(-1,9)))
def from_enu(x):
 B=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
 m=R.from_euler('xyz',x[:,[7,8,6]]).as_matrix()*x[:,None,3:6]
 return np.column_stack((x[:,:3]@B.T,(B@m@B.T).reshape(-1,9)))
def check():
 source=json.loads((ROOT/'levels.json').read_text(encoding='utf8'))
 ref=defaultdict(lambda:defaultdict(list))
 with (M/'instances.csv').open(encoding='utf-8-sig',newline='') as r:
  reader=csv.reader(r);next(reader)
  for k,g,f,*val in reader:ref[f][k].append([float(i) for i in val])
 result={};errors=0
 for name,s in source.items():
  with (ROOT/s['file']).open('rb')as fd,mmap.mmap(fd.fileno(),0,access=mmap.ACCESS_READ)as stream:
   poses,res=unpack(stream)
  for k,v in res.items():
   if k in s:assert v==s[k],(name,k,v,s[k])
  if s['archive']=='geometry.nau':
   expect=ref[s['file']]
   assert set(expect)==set(poses),(set(expect)^set(poses))
   e1=e2=0.
   for k,rows in expect.items():
    src=from_enu(np.array(rows));actual=transformed(poses[k])
    assert len(src)==len(actual),(k,len(src),len(actual))
    # Check both ways to avoid accepting a missing placement next to a duplicate.
    for A,B in ((src,actual),(actual,src)):
     di,i=cKDTree(A).query(B)
     e1=max(e1,float(np.max(np.abs(A[i,:3]-B[:,:3]))));e2=max(e2,float(np.max(np.abs(A[i,3:]-B[:,3:]))))
   assert e1<.001 and e2<.0001,(name,e1,e2)
   res.update(max_error_metres=e1,max_basis_error=e2)
  result[name]=res
  print(name,res['placements'],res['gpu_instances'],'GPU','OK',flush=True)
 (M/'exchange_checks.json').write_text(json.dumps(result,indent=1),encoding='utf8')
if __name__=='__main__':check()
