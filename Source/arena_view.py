"""Shot presets for S-12 gym study. Keys switch between basketball and a welcome ceremony."""
from mathutils import Euler
import bpy,math
filename='Arena_Hall.blend'
info=('南京审计大学 · 体育健身中心室内局部 | 1 BU = 1 m','据空馆和补拍图 9、11 估算。原点为木地板中心。座席、吊旗、设备与典礼家具为场景示意。','01–04 篮球场 | 05–08 典礼模式。按帧切换布置。')
cams=[
 (1,'主看台 · 红紫座椅',(13.672,-26.82,10.53),(-2.821,4.981,4.54),16.293),
 (2,'球员视角 · 中线',(-9.742,-8.822,1.731),(6.23,1.457,3.88),21.721),
 (3,'篮架与计时牌',(10.722,-6.167,1.864),(13.919,1.594,4.215),24.942),
 (4,'长边看台 · 横向全景',(.234,-26.622,10.039),(0,2.117,4.418),16.818),
 (5,'典礼 · 图 9 视角',(9.639,-27.362,10.681),(-.992,6.599,5.33),16.724),
 (6,'典礼 · 图 11 视角',(10.216,-26.732,10.457),(10.186,-.937,3.59),34.81),
 (7,'典礼 · 观众入场',(-15.032,.014,1.675),(10.81,.014,3.461),22.742),
 (8,'典礼 · 台上回望',(10.826,5.46,2.586),(-6.744,-.168,3.771),18.734)]
def prepare(s,sun,so,cols):
 s.name='新体育馆 · S-12 | Indoor Arena'
 s.frame_end=8;s.cycles.max_bounces=9;s.cycles.diffuse_bounces=4
 s.cycles.glossy_bounces=3
 sun.animation_data_clear();so.animation_data_clear();sun.energy=0.
 for i in range(1,9):
  s.view_settings.exposure=.26 if i<=4 else .189
  s.view_settings.keyframe_insert(data_path='exposure',frame=i)
def finish(s,cols):
 for key in ['hoop','event','light']:
  for ob in list(cols[key].objects):
   if key=='light' and not ob.name.startswith('典礼'):continue
   for i in (1,4,5,8):
    hide=(i>=5)==(key=='hoop')
    for k in ('hide_viewport','hide_render'):
     setattr(ob,k,hide)
     ob.keyframe_insert(data_path=k,frame=i)
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.clip_start=.039;v.region_3d.view_distance=20.;v.region_3d.view_location=(0,0,4.3)
   v.region_3d.view_rotation=Euler((math.radians(79),0,math.radians(23))).to_quaternion()
   v.region_3d.view_perspective='CAMERA'
 s.frame_set(1)
