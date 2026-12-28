"""Qinyuan apartment furniture study. Axonometric plan and standing shots."""
from mathutils import Vector
import bpy,math
filename='Qinyuan_Rooms.blend'
info=('沁园 · 学生宿舍五种样间 | 1 BU = 1 m','2025、2026 年家具征求意见图。南侧以 4220 × 3330 尺寸线为准。北侧用公寓床作尺度拟合。窗景为示意。','01–03 南侧四人间 | 04–05 北侧三人间 | 06–07 北侧四人间 | 08–10 俯视平面 | 11–14 立面剖视 | 15–18 南侧三人间 | 19–22 中走梯四人间')
cams=[
 (1,'南侧 · 入门望向阳台',(.543,1.404,1.397),(-.244,-1.494,1.204),17.32),
 (2,'南侧 · 窗前望向书桌',(-.127,-2.041,1.443),(.078,1.628,1.427),17.091),
 (3,'南侧 · 衣柜与上下铺',(.767,.891,1.583),(-1.009,-.284,1.143),19.822),
 (4,'北侧三人间 · 外挂梯',(33.023,1.204,1.338),(35.141,-.791,1.33),17.2),
 (5,'北侧三人间 · 窗边书桌',(34.971,-.335,1.383),(36.69,.794,1.133),21.39),
 (6,'北侧四人间 · 朝向飘窗',(69.904,-1.311,1.526),(70.084,1.004,1.354),15.482),
 (7,'北侧四人间 · 朝向入口',(70.136,1.359,1.295),(69.908,-.943,1.391),15.268)]
for i,x in enumerate((0,35,70)):
 cams.append((8+i,['南侧阳台 · 俯视','北侧三人间 · 俯视','北侧四人间 · 俯视'][i],(x,-.674 if not i else .181,11),(x,-.674 if not i else .181,0),34.))
cams += [
 (11,'南侧 · 上下铺与衣柜',(3.571,0,1.406),(-1.624,0,1.406),35.106),
 (12,'南侧 · 上下铺与书桌',(-3.571,0,1.406),(1.624,0,1.406),35.106),
 (13,'北侧 · 床头挂梯',(70,-3.531,1.384),(70,1.348,1.384),26.402),
 (14,'北侧 · 外挂梯',(35,3.554,1.384),(35,-1.433,1.384),26.402)]
cams += [
 (15,'13、14 栋 · 三人间',(105.32,1.892,1.473),(104.987,-1.514,1.301),16.703),
 (16,'13、14 栋 · 双人组合床',(108.731,0,1.404),(103.511,0,1.404),34.44),
 (17,'13、14 栋 · 单人组合床',(101.269,0,1.404),(106.489,0,1.404),34.44),
 (18,'13、14 栋 · 平面',(105.,-.674,11),(105.,-.674,0),34.),
 (19,'10 栋 · 入户望向阳台',(140.023,-3.061,1.594),(139.871,2.272,1.288),16.117),
 (20,'10 栋 · 柜梯与书桌',(140.134,2.818,1.59),(139.853,-1.022,1.274),18.491),
 (21,'10 栋 · 侧剖',(143.914,-.291,1.468),(138.429,-.291,1.468),30.45),
 (22,'10 栋 · 平面',(140.,.531,13),(140.,.531,0),34.)]
plans=(8,9,10,18,22)
def prepare(s,sun,so,cols):
 s.frame_set(1)
 s.world.node_tree.animation_data_clear()
 for mat in bpy.data.materials:
  if mat.node_tree:mat.node_tree.animation_data_clear()
 s.name='沁园 · 学生公寓 | 5 room types'
 s.frame_end=22;s.cycles.max_bounces=10;s.cycles.diffuse_bounces=5;s.cycles.glossy_bounces=3
 sun.animation_data_clear();so.animation_data_clear();sun.energy=3.012
 so.rotation_euler=Vector((-.255,.86,-.424)).to_track_quat('-Z','Y').to_euler()
 sun.angle=math.radians(3.2)
 for i in range(1,23):
  s.view_settings.exposure=.37 if i<4 else (1.036 if i in plans else .246)
  sun.energy=1.531 if i in plans else 3.012
  sun.keyframe_insert(data_path='energy',frame=i)
  so.rotation_euler=Vector((-.114,.142,-1.) if i in plans else (-.255,.86,-.424)).to_track_quat('-Z','Y').to_euler()
  so.keyframe_insert(data_path='rotation_euler',frame=i)
  s.view_settings.keyframe_insert(data_path='exposure',frame=i)
def finish(s,cols):
 for k in ['ceil','view','light']:
  for ob in list(cols[k].objects):
   for i in [1,7,8,10,11,17,18,19,21,22]:
    for which in ['hide_viewport','hide_render']:
     setattr(ob,which,i in plans)
     ob.keyframe_insert(data_path=which,frame=i)
 for m in s.timeline_markers:
  if m.frame in plans:
   c=m.camera.data;c.type='ORTHO';c.ortho_scale=11.65 if m.frame in (8,18) else 15.345 if m.frame==22 else 7.54
   c.clip_start=10.417 if m.frame==22 else 8.49
  if m.frame in (11,12,13,14,16,17,21):m.camera.data.clip_start=3.731 if m.frame in (16,17) else 3.914 if m.frame==21 else 3.574
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.clip_start=.017;v.region_3d.view_distance=3.6;v.region_3d.view_location=(0.,0.,1.332)
   v.region_3d.view_rotation=Vector((.048,-1.,-.021)).to_track_quat('-Z','Y').to_euler().to_quaternion()
   v.region_3d.view_perspective='CAMERA'
 s.frame_set(1)
