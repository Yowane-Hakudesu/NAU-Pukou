"""Inspect the saved Blender file and cache its evaluated signage for exchange.
Run in Blender with --factory-startup -b FILE.blend -P Source/index_blend.py.
The original is opened for reading only. No changes to disk paths are made.
"""
from pathlib import Path
import bpy,sys,os,math,json,zipfile,numpy as np
src=Path(__file__).resolve().parent
root=src.parent
name=Path(bpy.data.filepath).stem
s=bpy.context.scene
identifier={'NAU_Pukou':'geometry','Arena_Hall':'arena','Deyi_Study':'study','Classroom':'classroom','Qinyuan_Rooms':'qinroom'}[name]
with zipfile.ZipFile(src/(identifier+'.nau')) as ar:
 info=json.loads(ar.read('scene.json'))
def f(v):return [round(x,7)for x in v]
def read(seq,k,n,ty):
 a=np.empty((len(seq),n),ty);seq.foreach_get(k,a.ravel());return a
def val(v):return round(float(v),5)
portables=[i for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file]
missing=[i.filepath for i in portables if not Path(bpy.path.abspath(i.filepath)).is_file()]
absolute=[i.filepath for i in portables if not i.filepath.startswith('//')]
outside=[i.filepath for i in portables if not Path(bpy.path.abspath(i.filepath)).resolve().is_relative_to(root)]
cameras=[]
for m in sorted(s.timeline_markers,key=lambda t:t.frame):
 ob=m.camera
 if not ob:continue
 s.frame_set(m.frame)
 pose=dict(frame=m.frame,title=m.name,position=f(ob.location),target=f(ob.get('lens_target',ob.location)),lens_mm=val(ob.data.lens),sensor_mm=val(ob.data.sensor_width),clip_m=[val(ob.data.clip_start),val(ob.data.clip_end)],exposure=val(s.view_settings.exposure),projection=ob.data.type)
 if ob.data.type=='ORTHO':pose['width']=val(ob.data.ortho_scale)
 cameras.append(pose)
s.frame_set(1)
data={};markers=[]
objects=[o for o in s.objects if o.name.startswith('铭牌 · ') and o.type=='MESH']
if info['texts']:assert len(objects)==len(info['texts']),(len(objects),len(info['texts']))
for i,label in enumerate(info['texts']):
 j0=np.array(label['p'])
 ob=min(objects,key=lambda b: np.linalg.norm(np.array(b.location)-j0))
 objects.remove(ob)
 assert np.linalg.norm(np.array(ob.location)-j0)<.003,(ob.name,label['body'])
 m=ob.data;m.calc_loop_triangles()
 M=np.array(ob.matrix_world,dtype=np.float64)
 p=read(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
 tri=read(m.loop_triangles,'vertices',3,'i')
 if np.linalg.det(M[:3,:3])<0:tri=tri[:,::-1]
 # The font file is not embedded in the cache. Only the triangles of placed words are kept.
 data['p'+str(i)]=np.asarray(p,'f')
 data['t'+str(i)]=np.ascontiguousarray(tri)
 markers.append(dict(text=label['body'],label_index=i,triangles=len(tri),p=f(ob.location),group=label['group']))
if data:np.savez_compressed(src/(identifier+'_signs.npz'),**data)
report=dict(file=Path(bpy.data.filepath).name,blender=bpy.app.version_string,engine=s.render.engine,units=s.unit_settings.system,scale=s.unit_settings.scale_length,objects=len(s.objects),materials=len(bpy.data.materials),meshes=len(bpy.data.meshes),instance_count=sum(len(q[2]) for q in info['instances']),images=len(portables),missing=missing,absolute=absolute,outside=outside,
 lights=sum(o.type=='LIGHT' for o in s.objects),colliders=sum(o.name.startswith('UCX_')for o in s.objects),labels=len(markers),frames=s.frame_end,cameras=cameras)
report['fonts']=[f.name for f in bpy.data.fonts if f.filepath and f.users]
report['tagged_objects']=sum(o.get('NAU_ID')!=None for o in s.objects)
report['issues']=[]
if not (s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1. and s.render.engine=='CYCLES'):report['issues'].append('Units or engine')
if s.frame_end!=len(cameras) or len(set(c['frame']for c in cameras))!=s.frame_end:report['issues'].append('Missing camera')
if missing or absolute or outside or report['fonts']:report['issues'].append('External assets')
if report['colliders']!=len(info['colliders']):report['issues'].append('Missing collision shells')
if not all(c['position']!=c['target']for c in cameras):report['issues'].append('Camera target')
(src/(identifier+'_verified.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
print('REOPEN',name,'images',len(portables),'missing',missing[:2],'nonlocal',absolute[:2],'fonts',report['fonts'],'shots',len(cameras),'signs',len(markers),'problems',report['issues'],flush=True)
if report['issues']:raise RuntimeError(report['issues'])
