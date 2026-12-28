"""Build Blender project from metric mesh cache. No network access required."""
import sys,os,json,zipfile,time,math,re,gc
from math import radians,sin,cos,pi
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Matrix,Euler
SRC=Path(__file__).resolve().parent;ROOT=SRC.parent
sys.path.insert(0,str(SRC))
import shaders as sh
from shaders import node,link,day,lin,create
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.name='南审 · 浦口 | NAU Pukou'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.;s.unit_settings.length_unit='METERS'
s.render.engine='CYCLES'
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='16';s.render.image_settings.compression=18
s.render.film_transparent=False
s.render.use_simplify=True
s.cycles.samples=64;s.cycles.preview_samples=16;s.cycles.max_bounces=7;s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=3;s.cycles.transparent_max_bounces=10
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_use_gpu=False
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.014
s.cycles.sample_clamp_indirect=6.
s.cycles.texture_limit='512';s.cycles.texture_limit_render='4096'
s.cycles.device='GPU'
s.render.filepath='//Renders/NAU_'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
day(s.view_settings,'exposure',.4,.57,1.12)
s.render.fps=24;s.frame_start=1;s.frame_end=61;s.frame_set(1)
study=bool(os.getenv('NAU_STUDY'))
interior=os.getenv('NAU_ROOM')
if interior not in (None,'arena','classroom','qinroom'):raise ValueError(interior)
f=zipfile.ZipFile(SRC/(interior+'.nau' if interior else 'study.nau' if study else 'geometry.nau'));data=json.loads(f.read('scene.json'))
cols={};obs={}
def sub(name,parent=None):
 c=bpy.data.collections.new(name);(parent or s.collection).children.link(c);return c
for k,v in data['groups'].items():
 c=cols[k]=sub(v)
 if k in ['future','proxy','proto']:
  c.hide_render=True;c.hide_viewport=True
def group(key):
 if key in cols:return cols[key]
 p=key.rsplit('/',1);cols[key]=sub(p[1],group(p[0]));return cols[key]
def add(name,d,grp,loc=(0,0,0),a=0):
 b=bpy.data.objects.new(name,d);group(grp).objects.link(b)
 b.location=loc;b.rotation_euler.z=radians(a);obs[name]=b
 return b
def mesh_from_bin(h):
 b=f.read(h['mesh']);nv,nf,nc=h['nv'],h['nf'],h['nc']
 i=0
 def fetch(dtype,n):
  nonlocal i
  t=np.frombuffer(b,dtype,count=n,offset=i);i+=t.nbytes
  return t
 v=fetch('f',3*nv);sizes=fetch('B',nf);ix=fetch('i',nc);mi=fetch('B',nf);uv=fetch('f',nc*2)
 if h['name'].startswith('南门 · 三旗台') and 'PetalGold' in h['mats']:
  # Back of the central flag, offset by the separation of its two prints.
  stars=np.flatnonzero(mi==h['mats'].index('PetalGold'))
  assert (sizes[stars]==3).all()
  loops=((np.cumsum(sizes,dtype='i')-sizes)[stars,None]+np.arange(2,-1,-1)).ravel()
  coords=v.reshape(-1,3)[ix[loops]].copy()
  coords[:,1]+=.032
  v=np.r_[v,coords.ravel()]
  sizes=np.r_[sizes,sizes[stars]]
  mi=np.r_[mi,mi[stars]]
  uv=np.r_[uv,uv.reshape(-1,2)[loops].ravel()]
  ix=np.r_[ix,np.arange(nv,nv+len(loops),dtype='i')]
  nv+=len(loops);nc+=len(loops);nf+=len(stars)
 m=bpy.data.meshes.new(h['name'])
 m.vertices.add(nv);m.vertices.foreach_set('co',v)
 m.loops.add(nc);m.loops.foreach_set('vertex_index',ix)
 m.polygons.add(nf);m.polygons.foreach_set('loop_start',np.cumsum(sizes,dtype='i')-sizes)
 for mat in h['mats']:m.materials.append(create(mat))
 m.polygons.foreach_set('material_index',mi.astype('i'))
 # Blender 5.3 starts with interpolated normals. Preserve crisp ninety-degree corners.
 m.polygons.foreach_set('use_smooth',np.ones(nf,dtype=bool))
 m.update(calc_edges=True)
 if not h['smooth']:m.set_sharp_from_angle(angle=radians(31.))
 layer=m.uv_layers.new(name='UV_Metres',do_init=False)
 layer.uv.foreach_set('vector',uv)
 grp=h['group'];code=h.get('code')
 if code:
  site=lookup[code]
  grp+='/'+code+'  '+site['label']
 ob=add(h['name'],m,grp,h['frame'][:3],h['frame'][3])
 if h['group']=='water/实拍推定 · 近岸平台':
  for fld in ('hide_render','hide_viewport'):sh.setkeys(ob,fld,{1:True,29:True,30:False,31:True,94:True,95:False,96:True})
 if code:
  ob["NAU_ID"]=code;ob['reference_class']=site['evidence']
 if h['bevel']>0:
  mod=ob.modifiers.new('收边 · 米','BEVEL');mod.width=h['bevel'];mod.segments=2
  mod.harden_normals=True;mod.use_clamp_overlap=True;mod.limit_method='ANGLE';mod.angle_limit=.56;mod.show_viewport=False
 return ob
lookup={p['code']:p for p in data['manifest']}
for h in data['objects']:mesh_from_bin(h)
print('Campus meshes',len(obs),flush=True)
if any(o[0]=='topiary' for o in data['instances']) and not 'topiary' in obs:
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1.,location=(0,0,0))
 t=bpy.context.object;t.name='topiary';t.data.materials.append(create('Leaf2'));t.location.z=1.
 for c in list(t.users_collection):c.objects.unlink(t)
 cols['proto'].objects.link(t);obs[t.name]=t
if not study and not interior and (SRC/'plants.blend').is_file():
 with bpy.data.libraries.load(str(SRC/'plants.blend'),link=False) as (inputs,dst):
  dst.objects=inputs.objects
 for i in dst.objects:
  if i:cols['proto'].objects.link(i);obs[i.name]=i
def instances(key,g,points):
 if key not in obs:raise ValueError('Missing prototype '+key)
 p=np.asarray(points,'f');m=bpy.data.meshes.new(key+'_points')
 m.vertices.add(len(p));m.vertices.foreach_set('co',np.ascontiguousarray(p[:,:3]).ravel());m.update()
 for k,v in [('size',p[:,3:6]),('yaw',p[:,[7,8,6]] if p.shape[1]>7 else np.column_stack([np.zeros((len(p),2),'f'),p[:,6]]))]:
  a=m.attributes.new('site_'+k,'FLOAT_VECTOR','POINT')
  a.data.foreach_set('vector',np.ascontiguousarray(v,dtype='f').ravel())
 ob=add(f'{key}  × {len(p)}',m,g)
 if key=='walker8' and len(p)==1:
  # The two supplied plaza references were taken seven seconds apart.
  ob['pose_note']='广场取景示意，60 / 61 号取景时使用不同的行走位置。'
  from shaders import setkeys
  setkeys(ob,'location',{1:(0.,0.,0.),60:(0.,0.,0.),61:(-5.96,-5.96,0.),62:(0.,0.,0.)})
 mod=ob.modifiers.new('实例分布 · '+key,'NODES')
 t=bpy.data.node_groups.new('Scatter · '+key,'GeometryNodeTree');mod.node_group=t
 t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 inp=node(t,'NodeGroupInput',-470,360);out=node(t,'NodeGroupOutput',250,220)
 pt=node(t,'GeometryNodeInstanceOnPoints',-20,230)
 oi=node(t,'GeometryNodeObjectInfo',-484,230);oi.inputs['Object'].default_value=obs[key];oi.inputs['As Instance'].default_value=True
 link(t,inp.outputs['Geometry'],pt.inputs['Points'])
 if 'preview0' in obs and key.startswith(('tree_','avenue','crown','garden','wood','ridge','conifer','taxodium','palm','willow')):
  # An automatically selected viewport LOD prevents hundreds of millions
  # of instance triangles when navigating the live master scene.
  j=6 if key in ('conifer','taxodium') else (sum(map(ord,key))%5 if not key.endswith('9') else 3)
  if j==3 and not key.endswith('9'):j=5
  fast=node(t,'GeometryNodeObjectInfo',-972,90)
  fast.inputs['Object'].default_value=obs['preview'+str(j)]
  fast.inputs['As Instance'].default_value=True
  viewport=node(t,'GeometryNodeIsViewport',-834,643)
  sw=node(t,'GeometryNodeSwitch',-256,391);sw.input_type='GEOMETRY'
  link(t,viewport.outputs[0],sw.inputs['Switch'])
  link(t,oi.outputs['Geometry'],sw.inputs['False']);link(t,fast.outputs['Geometry'],sw.inputs['True'])
  link(t,sw.outputs[0],pt.inputs['Instance'])
  ob['viewport_LOD']='视口自动使用轻量树冠，渲染使用逐枝叶片。'
 else:link(t,oi.outputs['Geometry'],pt.inputs['Instance'])
 for k,y,idx in [('size',-292,'Scale'),('yaw',-81,'Rotation')]:
  a=node(t,'GeometryNodeInputNamedAttribute',-459,y);a.data_type='FLOAT_VECTOR'
  a.inputs['Name'].default_value='site_'+k;link(t,a.outputs['Attribute'],pt.inputs[idx])
 link(t,pt.outputs['Instances'],out.inputs[0])
for item in data['instances']:instances(*item)
f.close()
print('Instanced prototypes',len(data['instances']),flush=True)
def aim(ob,vec):ob.rotation_euler=Vector(vec).to_track_quat('-Z','Y').to_euler()
for i,k in enumerate(data['lights']):
 l=bpy.data.lights.new(k['name'],'AREA' if k['direction'] else 'POINT');l.color=k['color']
 if k['direction']:l.shape='DISK';l.size=k['size']
 else:l.shadow_soft_size=k['r']
 day(l,'energy',0,k['power']*1.56,k['power']*(2.16 if k['name'] in ['路灯','城道路灯','栈桥低灯','曲桥 · 灯','竹篱 · 步灯','竞慧 · 洗墙灯','雨夜路灯'] else 1.38))
 if k['name']=='雨夜路灯':sh.setkeys(l,'energy',{28:k['power']*1.57,29:k['power']*2.34,30:k['power']*1.57})
 if k['name']=='廉园 · 林间漫射':day(l,'energy',k['power'],k['power']*.064,0.)
 if k['name'] in ('沁园 · 中庭檐灯','泽园 · 临窗餐位'):
  day(l,'energy',k['power']*1.121,k['power']*1.493,k['power']*1.31)
 if study or interior:
  l.animation_data_clear();l.energy=k['power']
 b=add(k['name']+f' · {i+1:03d}',l,'light',k['p'])
 if k['direction']:aim(b,k['direction'])
sh.world(s)
sun=bpy.data.lights.new('太阳 · 直射光','SUN')
day(sun,'energy',4.08,.83,0)
day(sun,'color',(1.,.887,.715),(1.,.412,.212),(1.,.39,.15))
sun.angle=radians(.68)
# Match the overcast plates and the last few minutes of reflected sunset.
sh.setkeys(sun,'energy',{61:4.08,62:.327,63:.203,64:4.08,87:.073,89:.085,90:.21,97:4.08,98:.97,99:4.08,105:5.287,106:4.994,107:.316,108:4.08})
sh.setkeys(sun,'angle',{1:radians(.68),61:radians(.68),62:radians(15.),63:radians(14.),64:radians(.68),97:radians(.7),98:radians(9.1),99:radians(.69)})
sh.setkeys(s.view_settings,'exposure',{61:.4,62:1.195,63:1.226,64:.4,87:.467,89:.565,90:.57,97:.4,98:1.241,99:.4,105:.874,106:.832,107:1.384,108:.4,109:.724,110:.641,111:.596,112:.4,115:.376,116:.615,117:.809,118:.655,119:.606,120:1.23,121:1.14,122:1.11})
so=add('太阳 · 逐镜照度',sun,'cam',(20,-105,295))
def sunlight(az,ele):
 az,ele=map(radians,(az,ele))
 return Vector((-cos(az)*cos(ele),-sin(az)*cos(ele),-sin(ele))).to_track_quat('-Z','Y').to_euler()
# Per-camera sun bearings allow the east shoreline and western arcades to be lit
# from the direction of the matching morning or afternoon photographs.
sun_track={1:(-72,44),2:(-67,42),3:(-85,38),4:(-31,35),5:(-98,42),6:(-54,37),7:(-74,38),8:(-42,46),9:(-71,42),10:(-57,43),11:(-209,4.1),12:(-204,5.2),13:(-196,5.9),14:(-211,3.6),15:(-212,4.6),16:(-207,5.5),20:(-205,4.3),21:(-201,2.8),30:(-201,2.8),31:(-23,31.5),32:(-63,39),33:(-76,38),34:(-68,40),35:(-32,41),36:(-59,41),37:(-134,30),38:(-151,53),39:(-93,43),40:(-56,44),41:(-64,39),48:(-57,38),49:(-55,48),50:(-44,42),51:(-66,38),52:(-28,29),53:(-117,39),54:(-71,57),55:(-154,28),56:(139,38),57:(-15,35),58:(-13,38),59:(24,32),60:(-85,50),61:(-85,50)}
import survey_views
sun_track.update(survey_views.sun)
sh.setkeys(so,'rotation_euler',{k:sunlight(*v)for k,v in sun_track.items()})
# Positions and lens fields are in metres and 36 mm sensor-equivalent millimetres.
cameras=[
(1,'全校鸟瞰',(1310,-1425,1610),(10,145,12),42),
(2,'润泽湖鸟瞰',(441,-530,302),(32,-23,13),46),
(3,'润泽广场 · 人视',survey_views.axis(-2.67,177.63,2.866),(3.7,.28,12.98),45.8),
(4,'长栈桥 · 东岸',(160,-9,2.94),(5,4.1,14.82),44),
(5,'南门 · 校名石',(369.45,-365.63,1.59),(339,-335,2.23),46),
(6,'得一楼 · 东南立面',survey_views.axis(11.434,177.765,2.864),(1.6,-1.2,7.5),34.9),
(7,'林荫 · 中轴',(263.89,-260.08,6.71),(8,4.1,21.),46),
(8,'体育 · 润园',(407,513,248),(174,345,6),43.7),
(9,'四院 · 泽园',(-606,134,278),(-351,397,18),37.6),
(10,'得一楼 · 屋顶',(129,-160,126),(0,0,13),61),
(11,'斜阳 · 润泽湖',survey_views.axis(-9.453,177.717,2.82),(-7,-5.4,11.97),43.9),
(12,'落日 · 中轴',(349,-450,120),(3,34,25),43),
(13,'日暮 · 栈桥',(159,-50,2.57),(2.5,.88,13.6),43),
(21,'蓝调 · 得一楼',survey_views.axis(4.84,177.63,2.91),(7.5,-1,11.7),45.6),
(22,'夜间 · 鸟瞰',(388,-463,174),(23,5,12),46),
(23,'夜间 · 校门',(373.2,-365.8,3.51),(332,-333.1,2.0),47),
(24,'夜间 · 东岸',(164,-20,3.28),(0,1,13.9),45),
(31,'树下 · 东岸',(154.71,47.59,2.66),(0,5.65,10.47),28.65),
(32,'正门 · 中轴全景',(415.74,-411.01,14.72),(77.6,-73.9,6.71),48),
(33,'门前 · 镜池',(362.96,-348.61,1.82),(344.38,-341.12,1.89),32),
(34,'南岸 · 校道',(205.97,-200.17,1.42),(3.52,0,13.27),52),
(14,'日落 · 门前',(376.32,-370.12,3.98),(329,-324.43,3.23),43),
(25,'竞慧楼 · 院落暮色',(87.96,109.56,3.67),(88.64,151.51,13.66),20.9),
(26,'白帆 · 山阶',(-260.18,272.98,19.22),(-239.55,281.61,26.63),23.75),
(35,'半霞池 · 曲桥',(-51.21,217.68,15.8),(-81.84,317.38,3.03),44),
(36,'竞慧楼 · 正庭',(87.96,109.56,3.67),(88.64,151.51,13.66),20.9),
(37,'竞秀楼 · 正庭',(161.5,-2.41,3.11),(202.6,12.15,10.02),24),
(38,'白帆 · 龙脉山',(-259.64,273.1,19.43),(-239.55,281.61,25.66),23.51),
(39,'水上音乐台',(-211,466,76),(-179,436.83,17.8),42),
(40,'半霞池 · 小桥',(-52.,288.72,37.),(-88.85,322.82,3.9),34),
(41,'中轴 · 北望老山',(246,-280,101),(0,0,18),37),
(42,'行政区 · 中和楼',(247.8,-87.52,69.5),(341.4,27.14,16.1),41.5),
(43,'生活区 · 润园食堂',(97.63,355.22,51.18),(37.32,443.42,13.57),34.11),
(44,'宿舍 · 润园',(41.,570.,107.),(-104,700,15.27),36.8),
(45,'教室 · 敏达敏行',(61.82,-54.03,109.51),(-75,-147.84,11.9),40.7),
(46,'南区 · 体育健身中心',(286.51,-697.8,132.86),(123.7,-487.6,10.9),40.),
(47,'沁园 · 东部校园',(725.,-125.,329.),(387.08,167.3,17.52),35.6),
(48,'全校 · 俯视',(4.5,92.4,2250),(4.5,92.71,1.),27.31),
(49,'致明楼 · 俯瞰',(570.61,-43.72,101.75),(460.89,28.,15.27),35.71),
(50,'藏龙山 · 书局',(393.29,-112.43,24.34),(403,-75.19,10.57),30.88),
(51,'沁园 · 莲池',(482.63,185.71,37.6),(523.63,165.27,5.11),33.89),
(52,'中和楼 · 庭前',(345.87,3.32,14.27),(310.88,28.56,15.46),22.01),
(53,'廉园 · 诚信亭',(506.77,158.78,4.358),(502.981,175.42,4.939),32.87),
(54,'廉园 · 莲桥',(501.78,173.07,3.974),(496.67,186.31,3.462),37.2),
(55,'廉园 · 荷塘',(504.76,160.54,3.16),(505.872,175.55,4.954),28.01),
(56,'生活区 · 润园西北广场',(2.991,476.31,6.628),(31.32,447.428,10.371),24.11),
(57,'泽园 · 餐厅东廊',(-257.239,-19.43,54.727),(-341.31,45.43,21.543),38.971),
(58,'沁园 · 餐厅和运动场',(484.07,65.182,96.579),(337.21,110.7,12.77),33.24),
(59,'澄园 · 美食街',(-398.,-249.38,56.194),(-469.849,-193.822,15.78),28.4),
(60,'得一 · 台阶远望',(232.84,-206.58,1.295),(11.66,11.66,3.85),41.735),
(61,'得一 · 旗台广角',survey_views.axis(1.,329.42,1.77),(212.77,-208.12,8.6),21.638),
(16,'落日 · 帆影',(-260.18,272.98,19.22),(-239.55,281.61,25.7),25.49),
(17,'落日 · 南区',(444,-742,237),(70,-383,18),38.),
(18,'落日 · 生活区',(-463,-93,63.),(-355,48.,22.),41.),
(27,'夜间 · 中轴天际线',(519,-572,109),(48,-33,25),38.),
(28,'夜间 · 田径场',(410,503,158),(183,335,12),39.),
(15,'日落 · 树下',(154.71,47.59,2.66),(0,5.65,10.47),28.65)]
cameras+=survey_views.cameras
s.frame_end=max(frame[0] for frame in cameras)
if study:
 import study_view
 cameras=study_view.cams
 study_view.prepare(s,sun,so,cols)
if interior:
 import importlib
 room_view=importlib.import_module(interior+'_view')
 cameras=room_view.cams
 room_view.prepare(s,sun,so,cols)
for frame,n,src,target,lens in cameras:
 d=bpy.data.cameras.new(n);d.sensor_width=36.;d.lens=lens;d.clip_end=15000;d.clip_start=.08 if src[2]<100 else 1.
 if not (study or interior) and frame in (93,96,97):
  d.dof.use_dof=True
  d.dof.focus_distance=(Vector(target)-Vector(src)).length
  d.dof.aperture_fstop=6.7 if frame==93 else 4.9;d.dof.aperture_blades=8
 if study and frame<=5:d.type='ORTHO';d.ortho_scale=201.2
 if not study and frame==48:d.type='ORTHO';d.ortho_scale=3190.
 b=add(f'{frame:02}  {n}',d,'cam',src)
 aim(b,Vector(target)-Vector(src));b['lens_target']=target
 marker=s.timeline_markers.new(n,frame=frame);marker.camera=b
 if frame==1:s.camera=b

# Keep letter geometry inside the model; no font installation required to view.
fonts={}
for k in data['texts']:
 fontname='STXINGKA.TTF' if k['script'] else 'simkai.ttf'
 if fontname not in fonts:
  fp=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/fontname
  if not fp.is_file():fp=Path(os.getenv('NAU_CJK_FONT','C:/Windows/Fonts/msyh.ttc'))
  fonts[fontname]=bpy.data.fonts.load(str(fp))
 c=bpy.data.curves.new(k['body'],'FONT');c.font=fonts[fontname]
 c.align_x='CENTER';c.align_y='CENTER';c.body='\n'.join(k['body']) if k['vertical'] else k['body']
 c.size=k['h'];c.space_line=1.15;c.space_character=1.195;c.extrude=.012;c.bevel_depth=.002;c.bevel_resolution=1;c.resolution_u=5
 c.materials.append(create(k['mat']));b=add('铭牌 · '+k['body'],c,k['group'],k['p'],k['a'])
 b.rotation_euler.x=pi*.5;b.scale.x=k['stretch']
if data['texts']:
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 for b in [q for q in bpy.data.objects if q.type=='FONT']:
  new=bpy.data.meshes.new_from_object(b.evaluated_get(dg),depsgraph=dg)
  o=bpy.data.objects.new(b.name+'_mesh',new);b.users_collection[0].objects.link(o)
  o.matrix_world=b.matrix_world.copy();nm=b.name;bpy.data.objects.remove(b,do_unlink=True);o.name=nm
 for c in list(bpy.data.curves):
  if c.users==0:bpy.data.curves.remove(c)
 for ff in list(fonts.values()):
  if ff.users==0:bpy.data.fonts.remove(ff)
# Optional review-only temporary ground, for unit tests of the library.
if os.getenv('LIB_TEST'):
 def ground(name,verts,faces,mat):
  m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.materials.append(create(mat));add(name,m,'site')
 ground('water',[(-1300,-1350,0),(1300,-1350,0),(1300,1350,0),(-1300,1350,0)],[(0,1,2,3)],'Water')
 def loop(r,h):return [(r*cos(a*pi/80),r*sin(a*pi/80),h) for a in range(160)]
 ground('bank',loop(86,0)+loop(56,5.58),[(i,(i+1)%160,(i+1)%160+160,i+160)for i in range(160)]+[list(range(160,320))],'Pitch0')
# Subtle optical bloom on practical sources
t=bpy.data.node_groups.new('NAU · 镜头','CompositorNodeTree')
s.compositing_node_group=t;t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
s.view_layers[0].use_pass_z=True
rl=node(t,'CompositorNodeRLayers',-1530,220)
# Atmospheric perspective based on metric ray distance. Do not tint the pure sky.
depth=rl.outputs['Depth']
def comp(op,x,y,xx,yy,title=''):
 return sh.mathop(t,op,x,y,xx,yy,title)
z0=node(t,'ShaderNodeValue',-1465,-182,'相机前的清晰区 / m')
vals={n:min(1990,max(68,src[2]*1.12))for n,title,src,dst,lens in cameras}
sh.setkeys(z0.outputs[0],'default_value',vals)
ext=node(t,'ShaderNodeValue',-1165,-405,'空气消光系数')
sh.setkeys(ext.outputs[0],'default_value',{n:(.000042 if n in (1,115) else .000057 if n in (117,120) else .000103 if n in (2,9,116,121) else .00025 if n<11 or n>=31 else .000335 if n<21 else .000331)for n in vals})
finite=comp('LESS_THAN',depth,14991,-833,210)
path=comp('SUBTRACT',depth,z0.outputs[0],-1210,38)
pos=comp('MAXIMUM',path,0,-989,20)
strength=comp('MULTIPLY',pos,ext.outputs[0],-781,-133)
trans=comp('POWER',.36787944,strength,-594,-144,'大气透过率')
veil=comp('SUBTRACT',1.,trans,-408,-115)
factor=comp('MULTIPLY',veil,finite,-239,-47)
air=node(t,'ShaderNodeMixRGB',-5,203,'老山 · 空气透视')
link(t,factor,air.inputs[0]);link(t,rl.outputs[0],air.inputs[1])
day(air.inputs[2],'default_value',(.238,.399,.634,1),(.314,.145,.127,1),(.018,.031,.071,1))
gl=node(t,'CompositorNodeGlare',261,210,'高光柔散')
gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High'
gl.inputs['Threshold'].default_value=1.58;gl.inputs['Strength'].default_value=.103;gl.inputs['Size'].default_value=.36
o=node(t,'NodeGroupOutput',568,235);link(t,air.outputs[0],gl.inputs[0]);link(t,gl.outputs[0],o.inputs[0])
# Wire collision shells are disabled by default.
proxy=bpy.data.meshes.new('Box · m')
proxy.from_pydata([(i,j,k) for k in (0,1)for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
for i,(n,x,y,z,w,d,h,a) in enumerate(data['colliders']):
 b=add('UCX_'+n+f'_{i:03d}',proxy,'proxy',(x,y,z),a);b.scale=(w,d,h);b.display_type='WIRE';b.hide_render=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.clip_end=16000;v.clip_start=.25
  v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True
  v.shading.cavity_type='WORLD'
  v.region_3d.view_distance=1170.;v.region_3d.view_location=(0,90,18)
  v.region_3d.view_rotation=Euler((radians(45),0,radians(42))).to_quaternion()
  v.region_3d.view_perspective='PERSP'
if study:study_view.finish(s,cols)
if interior:room_view.finish(s,cols)
s.frame_set(1)
s['project']='南京审计大学 · 浦口校区 | 1 BU = 1 m'
s['precision']='照片与公开图像拟合，非测绘成果。X 东，Y 北，Z 上，Z=0 润泽湖。'
s['shots']='01–10、31–86、96–115、125–133 日间 | 11–20、87–90、116–119 夕照 | 21–30、91–95、120–124 夜间'
if study:
 s['project']='南京审计大学 · 得一楼分层研究 | 1 BU = 1 m'
 s['precision']='按馆方楼层示意图推演。构造与动线仅供游戏原型测试。'
 s['shots']='01–05 各层剖视 | 06–10 室内人视'
if interior:
 s['project'],s['precision'],s['shots']=room_view.info
txt=bpy.data.texts.new('00  阅读我 · README')
txt.write(s['project']+'\n'+s['precision']+'\n\n按小键盘 0 进入相机，切换时间轴到指定帧。F12 渲染。\n\n'+'\n'.join(f'{n:02d}   {title}   {lens} mm' for n,title,src,dst,lens in cameras))
txt.write('\n\n工程材质从同级 Textures 目录相对读取，请整体移动目录。\n高精度局部与推算范围见项目说明。\n')
for im in bpy.data.images:
 if im.source=='FILE' and im.filepath:
  p=Path(bpy.path.abspath(im.filepath)).resolve()
  if not p.exists() and (ROOT/'Textures'/'Flora'/p.name).exists():p=ROOT/'Textures'/'Flora'/p.name
  if not p.exists():print('MISSING',p,flush=True)
  im.filepath_raw='//'+os.path.relpath(str(p),ROOT).replace('\\','/')
gc.collect()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/os.getenv('NAU_NAME',room_view.filename if interior else 'Deyi_Study.blend' if study else 'NAU_Pukou.blend')),compress=True,relative_remap=False)
print('SAVED',bpy.data.filepath,len(bpy.data.objects),'objects',len(bpy.data.images),'images',flush=True)

