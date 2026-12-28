"""Studio and walking cameras for the separate study file."""
import bpy,math
from mathutils import Euler
cams=[(i,'得一楼 · '+str(i)+'F 剖视',(-183,-111,315+i*4),(-12,14,7.8+(i-1)*4.32),37) for i in range(1,6)]
cams+= [
 (6,'总服务台',(5.02,-4.172,8.048),(13.71,.772,8.015),23.81),
 (7,'阅览室',(28.56,5.72,8.051),(21.067,18.565,7.902),22.71),
 (8,'门厅回望',(18.852,-16.588,8.11),(11.887,-4.203,8.87),20.586),
 (9,'二楼连廊',(4.814,-1.178,12.325),(20.438,-11.661,12.38),22.63),
 (10,'北翼阅览区',(29.28,7.701,16.72),(35.525,16.54,16.67),21.38)]
def prepare(s,sun,so,cols):
 s.name='得一楼 · 示意楼层 | NAU Study'
 s.frame_end=10;s.cycles.max_bounces=9;s.cycles.diffuse_bounces=4
 s.view_settings.animation_data_clear() if hasattr(s.view_settings,'animation_data_clear') else None
 sun.animation_data_clear();so.animation_data_clear()
 sun.energy=3.85;sun.color=(1.,.868,.72);sun.angle=math.radians(1.24)
 from mathutils import Vector
 so.rotation_euler=Vector((-.457,.641,-.829)).to_track_quat('-Z','Y').to_euler()
 for i in range(1,11):
  s.view_settings.exposure=.32 if i<=5 else .658
  s.view_settings.keyframe_insert(data_path='exposure',frame=i)
def finish(s,cols):
 # Object-level visibility keys also work with append and linked collections.
 for group,col in cols.items():
  if group not in ('outside','light') and not group.startswith(('L','Ceil')):continue
  for ob in col.objects:
   for f in range(1,8):
    b=bool(f<=5 and group!=('L'+str(f)))
    for prop in ['hide_render','hide_viewport']:
     setattr(ob,prop,b);ob.keyframe_insert(data_path=prop,frame=f)
 # Fit the footprint of each storey inside the landscape camera, with a constant border.
 from mathutils import Vector
 import numpy as np
 for f in range(1,6):
  b=next(m.camera for m in s.timeline_markers if m.frame==f)
  rot=b.rotation_euler.to_matrix()
  slots=[]
  for o in cols['L'+str(f)].objects:
   if '楼板与楼梯洞口' not in o.name:continue
   for v in o.data.vertices:
    for z in (0.,4.6):
     slots.append(tuple(rot.transposed()@(v.co+o.location+Vector((0.,0.,z)))))
  pts=np.asarray(slots)
  mid=.5*(pts.max(axis=0)+pts.min(axis=0))
  d0=np.ptp(pts,axis=0)
  mid[-1]+=372.
  b.location=rot@Vector(mid)
  b.data.ortho_scale=max(d0[0],d0[1]*16/9)*1.118
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.clip_start=.08;v.region_3d.view_distance=116.;v.region_3d.view_location=(-13,15,7)
   v.region_3d.view_rotation=Euler((math.radians(31),0,math.radians(29))).to_quaternion()
 s.frame_set(1)
