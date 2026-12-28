"""Bake ortho tree impostors directly from the original Blender geometry.
Run under Blender --factory-startup with working directory NAU_Work.
"""
from pathlib import Path
import bpy,os,json,math,mathutils
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
DEV=Path(os.getenv('NAU_WORK',ROOT.parent/'NAU_Work'))/'mapdev'
DIR=DEV/'foliage';DIR.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU'
s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('BAKE_THREADS','6'))
s.cycles.samples=int(os.getenv('BAKE_SAMPLES','12'))
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.transparent_max_bounces=18
s.cycles.use_denoising=False
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.026
s.render.resolution_percentage=100;s.render.resolution_x=s.render.resolution_y=int(os.getenv('BAKE_PIXELS','704'))
s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
s.render.use_simplify=True;s.cycles.texture_limit_render='1024'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.26
s.world=bpy.data.worlds.new('Softbox')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.759,.888,1,1)
bg.inputs[1].default_value=1.14
for i,vec in enumerate([(-.62,-.54,1.),(.9,.53,.77)]):
 l=bpy.data.lights.new('key'+str(i),'SUN');l.energy=3.15 if not i else 1.18;l.angle=.159
 l.color=(1.,.865,.631) if not i else (.841,.918,1.)
 o=bpy.data.objects.new('Sun',l)
 s.collection.objects.link(o);o.rotation_euler=Vector(vec).to_track_quat('Z','Y').to_euler()
c=bpy.data.cameras.new('studio')
c.type='ORTHO';c.clip_start=.01;c.clip_end=20
cam=bpy.data.objects.new('camera',c);s.collection.objects.link(cam);s.camera=cam
keys=['tree_A','tree_B','crown0','crown1','crown2','wood0','wood4','conifer','willow','taxodium','palm','fan_palm','shrubB','shrubC','shrubL','brush1']
if os.getenv('TREESET'):keys=os.environ['TREESET'].split()
with bpy.data.libraries.load(str(ROOT/'NAU_Pukou.blend'),link=False)as(src,dst):
 missing=[k for k in keys if k not in src.objects]
 assert not missing,missing
 dst.objects=keys[:]
for o in dst.objects:
 s.collection.objects.link(o);o.hide_render=True;o.hide_viewport=False
bpy.context.view_layer.update()
meta=json.loads((DIR/'bounds.json').read_text()) if (DIR/'bounds.json').exists()else {}
for o in dst.objects:
 name=o.name
 o.hide_render=False
 bb=[o.matrix_world@Vector(corner) for corner in o.bound_box]
 low=Vector([min(p[j]for p in bb)for j in range(3)])
 high=Vector([max(p[j]for p in bb)for j in range(3)])
 extent=high-low;center=(low+high)*.5
 dim=max(extent)*1.073;c.ortho_scale=dim
 meta[name]={'low':list(low),'high':list(high),'center':list(center),'span':dim}
 for label,axis in [('side',(0,-1,0)),('top',(0,0,1))]:
  q=Vector(axis)
  cam.location=center+q*(max(extent)+2.)
  cam.rotation_euler=q.to_track_quat('Z','Y').to_euler() if label=='side'else (0,0,0)
  path=DIR/(name+'_'+label+'.png')
  if path.is_file()and not os.getenv('REBAKE'):continue
  s.render.filepath=str(path)
  print('TREE',name,label,dim,flush=True)
  bpy.ops.render.render(write_still=True)
 o.hide_render=True
 (DIR/'bounds.json').write_text(json.dumps(meta,indent=1))
print('BAKED',len(meta))

