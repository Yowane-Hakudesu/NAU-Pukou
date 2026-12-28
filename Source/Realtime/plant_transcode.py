"""Blender background pass: read CC0 assets inside Source/plants.blend.
Exports UV-split indexed surfaces in the same coordinate system as the glTFs.
"""
from pathlib import Path
import os,json,bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]
WORK=Path(os.getenv('NAU_WORK',ROOT.parent/'NAU_Work'))
TMP=WORK/'godot-dev'/'prep'
TMP.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Source'/'plants.blend'),load_ui=False)
table={}
def pull(items,key,shape,t='f'):
 a=np.empty((len(items),)+shape,t);items.foreach_get(key,a.ravel());return a
for ob in sorted(bpy.context.scene.objects,key=lambda o:o.name):
 key=ob.name
 if key not in ('tree_A','tree_B','shrubB','shrubC','shrubL'):continue
 me=ob.data;me.calc_loop_triangles()
 p=pull(me.vertices,'co',(3,))[:,[0,2,1]];p[:,2]*=-1.
 n=pull(me.corner_normals,'vector',(3,))[:,[0,2,1]];n[:,2]*=-1.
 u=pull(me.uv_layers.active.data,'uv',(2,));u[:,1]=1.-u[:,1]
 v=pull(me.loops,'vertex_index',(),'i')
 f=pull(me.loop_triangles,'loops',(3,),'i')
 m=pull(me.loop_triangles,'material_index',(),'i')
 d={};a0=0;keys=[]
 for j,material in enumerate(me.materials):
  idx=f[m==j]
  if not len(idx):continue
  name=material.name.split(' | ')[-1]
  paths={Path(p.image.filepath).name for p in material.node_tree.nodes if p.type=='TEX_IMAGE'and p.image}
  items={k:next((v for v in paths if '_'+k+'_1k' in v),None)for k in ['diff','alpha','nor_gl','rough']}
  if not items['diff']:raise ValueError((name,paths))
  if name not in table:table[name]=items
  tags=(v[idx],n[idx],u[idx])
  corners=np.concatenate((tags[0][...,None].astype('f'),*tags[1:]),axis=2)
  _,ids,rev=np.unique(corners.reshape(-1,6),axis=0,return_index=True,return_inverse=True)
  iloop=idx.ravel()[ids]
  for prop,val in [('P',p[v[iloop]]),('N',n[iloop]),('U',u[iloop]),('F',rev.reshape(-1,3).astype('i'))]:
   d[prop+str(a0)]=val
  keys.append(name)
  a0+=1
  print(key,name,len(idx),'tris',len(iloop),'verts',items['alpha'],flush=True)
 d['keys']=np.array(keys)
 np.savez_compressed(TMP/(key+'.npz'),**d)
(TMP/'botanics.json').write_text(json.dumps(table,indent=2),encoding='utf8')

