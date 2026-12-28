"""Sitting and standing-height views of the teaching room prototype."""
from mathutils import Vector
import bpy,math
filename='Classroom.blend'
info=('南京审计大学 · 教室样间 | 1 BU = 1 m','补拍图 12 的座位、推拉绿板与吊顶细节。此教室是游戏用样间，未映射到具体门牌。','01 后排座位 | 02 教室全景 | 03 黑板与讲台 | 04 窗侧 | 05 椅背细节')
cams=[
 (1,'课间 · 座位视角',(1.567,-2.531,1.113),(-.645,4.366,1.213),24.32),
 (2,'后排 · 座位布置',(3.645,-4.508,1.714),(-.333,1.974,1.372),19.226),
 (3,'讲台 · 推拉板',(-2.663,1.674,1.569),(-.071,4.543,1.801),21.18),
 (4,'窗侧 · 吊顶与桌椅',(-3.13,3.836,1.719),(.519,-1.878,1.131),22.933),
 (5,'桌椅 · 磨损与书篮',(1.92,-3.304,1.048),(1.184,-1.616,.677),42.04)]
def prepare(s,sun,so,cols):
 s.name='教室样间 | Classroom'
 s.frame_end=5;s.cycles.max_bounces=9;s.cycles.diffuse_bounces=5
 sun.animation_data_clear();so.animation_data_clear();sun.energy=0.
 for i in range(1,6):
  s.view_settings.exposure=.057
  s.view_settings.keyframe_insert(data_path='exposure',frame=i)
def finish(s,cols):
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.clip_start=.034;v.region_3d.view_distance=4.;v.region_3d.view_location=(0,0,1.4)
   v.region_3d.view_rotation=Vector((-.12,1,-.019)).to_track_quat('-Z','Y').to_euler().to_quaternion()
   v.region_3d.view_perspective='CAMERA'
 s.frame_set(1)
