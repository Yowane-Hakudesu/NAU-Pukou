"""Render one or more saved camera markers. e.g. blender -b NAU_Pukou.blend -P Source/render.py -- 3 11"""
import bpy, os,sys,time
from pathlib import Path
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences
for typ in ([] if os.getenv('NAU_CPU') else ['OPTIX','CUDA','HIP','METAL','ONEAPI']):
 try:
  p.compute_device_type=typ;p.refresh_devices()
  if any(d.type==typ for d in p.devices):
   for d in p.devices:d.use=d.type==typ
   print('Compute',[(d.name,d.type) for d in p.devices if d.use],flush=True);s.cycles.device='GPU';break
 except (TypeError,RuntimeError):pass
else:s.cycles.device='CPU'
en=os.getenv
if en('NAU_THREADS'):
 s.render.threads_mode='FIXED'
 s.render.threads=int(en('NAU_THREADS'))
width=int(en('WIDTH','2560'));s.render.resolution_x=width;s.render.resolution_y=int(en('HEIGHT',round(width*.5625)))
s.render.resolution_percentage=100
s.cycles.samples=int(en('SAMPLES',64));s.cycles.adaptive_threshold=float(en('NOISE','.015'))
s.cycles.texture_limit_render=en('LIMIT','4096')
# The 4K compositor can be run on the same discrete GPU as the path tracer.
# Avoid a full-frame OpenImageDenoise scratch allocation in system RAM.
if en('NAU_OPTIX_DENOISE')=='1' and s.cycles.device=='GPU' and p.compute_device_type=='OPTIX':
 s.cycles.denoiser='OPTIX'
 s.cycles.denoising_use_gpu=True
 if hasattr(s.render,'compositor_device'):s.render.compositor_device='GPU'
 print('GPU denoise and compositing',flush=True)
if en('NAU_TILE'):
 s.cycles.use_auto_tile=True;s.cycles.tile_size=int(en('NAU_TILE'))
if en('NAU_MIP'):
 old=Path(bpy.data.filepath).parent/'Textures'
 target=Path(en('NAU_MIP')).resolve()
 changed=0
 for img in bpy.data.images:
  if img.source!='FILE' or img.packed_file or not img.filepath:continue
  f=Path(bpy.path.abspath(img.filepath)).resolve()
  if f.is_relative_to(old) and (target/f.relative_to(old)).is_file():
   img.filepath=str(target/f.relative_to(old));changed+=1
 print('MIP cache',changed,flush=True)
s.render.image_settings.color_depth='16' if width>=1920 else '8'
s.render.use_persistent_data=en('CACHE','1' if width<=1550 else '0')=='1'
s.render.use_compositing=en('COMP','1')=='1'
dest=Path(en('OUT_DIR',str(Path(bpy.data.filepath).parent/'Renders')))
dest.mkdir(exist_ok=True,parents=True)
frames=list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else [1,3,11]
if en('NAU_RADIUS'):
 # Optional in-memory preview filter. The saved master is never altered.
 import numpy as np
 from mathutils import Vector
 rad=float(en('NAU_RADIUS'))
 ctr=np.array([m.camera.get('lens_target',m.camera.location)[:2] for m in s.timeline_markers if m.frame in frames])
 def near(xy):
  return np.minimum.reduce([np.sum((xy-C)**2,axis=1) for C in ctr])<rad*rad
 s.frame_set(frames[0]);bpy.context.view_layer.update()
 for o in list(s.objects):
  if o.type=='LIGHT' and o.data.type!='SUN' and not near(np.array([o.location[:2]]))[0]:
   o.hide_render=True
  if o.type!='MESH' or o.hide_render:continue
  if any(c.hide_render for c in o.users_collection):continue
  m=o.data
  if 'site_yaw' in m.attributes and len(m.vertices):
   n=len(m.vertices)
   def read(el,k):
    a=np.empty(n*3,dtype='f');el.foreach_get(k,a);return a.reshape(-1,3)
   xyz=read(m.vertices,'co')
   ok=near(xyz[:,:2])
   if not np.any(ok):o.hide_render=True;continue
   if np.all(ok):continue
   out=bpy.data.meshes.new('review cloud')
   out.vertices.add(int(ok.sum()));out.vertices.foreach_set('co',np.ascontiguousarray(xyz[ok]).ravel())
   for name in ('site_yaw','site_size'):
    a=out.attributes.new(name,'FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',np.ascontiguousarray(read(m.attributes[name].data,'vector')[ok]).ravel())
   out.update();o.data=out
   continue
  if 'NAU_ID' in o or o.name.startswith('铭牌'):
   corners=np.asarray([(o.matrix_world@Vector(p))[:2] for p in o.bound_box])
   a,b=corners.min(0),corners.max(0)
   if not np.any(np.sum((ctr-np.clip(ctr,a,b))**2,axis=1)<rad**2):o.hide_render=True
 print('Review radius',rad,flush=True)
for frame in frames:
 s.frame_set(frame)
 marker=next(m for m in s.timeline_markers if m.frame==frame)
 s.camera=marker.camera
 s.render.filepath=str(dest/(en('PREFIX','NAU_')+f'{frame:02d}'+'.png'))
 print('RENDER',s.render.filepath,s.camera.name,s.view_settings.exposure,flush=True)
 bpy.ops.render.render(write_still=True)
 print('DONE',frame,flush=True)

