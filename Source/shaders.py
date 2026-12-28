"""Blender 5.x shader assembly; the material keys are shared with the mesh cache."""
from pathlib import Path
import bpy,math,json
from mathutils import Vector
from math import *
ROOT=Path(__file__).resolve().parents[1]
TX=ROOT/'Textures'
sets=json.loads((TX/'materials.json').read_text(encoding='utf8'))
cache={}
def lin(color):
 if isinstance(color,str):
  color=color.lstrip('#')
  color=tuple(int(color[i:i+2],16) for i in (0,2,4))
 return tuple((a/255/12.92 if a<10.32 else ((a/255+.055)/1.055)**2.4) for a in color)+(1,)
def node(t,kind,x=0,y=0,title=''):
 o=t.nodes.new(kind);o.location=(x,y)
 if title:o.label=title
 return o
def link(t,a,b):t.links.new(a,b)
def tex(path,non=False):
 p=Path(path);im=bpy.data.images.load(str(p.resolve()),check_existing=True)
 if non:im.colorspace_settings.name='Non-Color'
 return im
def setkeys(o,field,vals):
 for f,v in vals.items():
  setattr(o,field,v);o.keyframe_insert(data_path=field,frame=f)
def day(o,field,d=0,e=1,n=None):
 if n is None:n=e
 setkeys(o,field,{1:d,10:d,11:e,20:e,21:n,30:n,31:d,54:d,86:d,87:e,90:e,91:n,95:n,96:d,115:d,116:e,119:e,120:n,124:n,125:d,140:d,141:e,144:e,145:n,156:n})
def mathop(t,op,val1,val2,x,y,name=''):
 n=node(t,'ShaderNodeMath',x,y,name);n.operation=op
 for i,v in enumerate([val1,val2]):
  if isinstance(v,(int,float)):n.inputs[i].default_value=v
  else:link(t,v,n.inputs[i])
 return n.outputs[0]
def mix(t,a,b,fac,x,y,op='MIX'):
 m=node(t,'ShaderNodeMixRGB',x,y);m.blend_type=op
 for sock,val in zip(m.inputs,[fac,a,b]):
  if isinstance(val,bpy.types.NodeSocket):link(t,val,sock)
  else:sock.default_value=val
 return m.outputs[0]
def noise(t,co,sc,det,x,y):
 n=node(t,'ShaderNodeTexNoise',x,y);n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=.6
 link(t,co,n.inputs['Vector']);return n.outputs['Fac']
def ramp(t,co,c1,c2,x,y,lo=.25,hi=.75):
 r=node(t,'ShaderNodeValToRGB',x,y)
 r.color_ramp.elements[0].position=lo;r.color_ramp.elements[0].color=lin(c1)
 r.color_ramp.elements[1].position=hi;r.color_ramp.elements[1].color=lin(c2)
 link(t,co,r.inputs[0]);return r.outputs[0]
from palette import palette,glow,leaves
def create(key):
 if key in cache:return cache[key]
 title=sets[key]['label'] if key in sets else key
 m=bpy.data.materials.new('NAU | '+key+(' · '+title if key in sets else ''));m.use_nodes=True
 cache[key]=m;m['channel_id']=key
 t=m.node_tree;t.nodes.clear()
 p=node(t,'ShaderNodeBsdfPrincipled',220,160,title)
 out=node(t,'ShaderNodeOutputMaterial',720,150)
 link(t,p.outputs[0],out.inputs['Surface'])
 P=p.inputs
 if key in sets:
  spec=sets[key];m.diffuse_color=lin(spec['tint'])
  m['tile_width_m']=spec['metres'];m['source']=spec['scan']
  uv=node(t,'ShaderNodeTexCoord',-1370,260)
  mapper=node(t,'ShaderNodeVectorMath',-1180,290);mapper.operation='SCALE'
  mapper.inputs['Scale'].default_value=1/spec['metres']
  link(t,uv.outputs['UV'],mapper.inputs[0])
  reads={}
  for j,ch in enumerate(['BaseColor','ORM','NormalGL']):
   v=node(t,'ShaderNodeTexImage',-930,465-j*345,ch);v.image=tex(TX/key/(key+'_'+ch+'.png'),j>0)
   link(t,mapper.outputs[0],v.inputs[0]);reads[ch]=v.outputs['Color']
  split=node(t,'ShaderNodeSeparateColor',-530,86,'AO / Roughness / Metallic')
  link(t,reads['ORM'],split.inputs[0]);link(t,split.outputs[1],P['Roughness']);link(t,split.outputs[2],P['Metallic'])
  color=mix(t,reads['BaseColor'],split.outputs[0],.36,-549,492,'MULTIPLY')
  if key in ['Grass','Clover','Road','Granite','Slate','Deyi','Paver','Concrete','Academy','College','Council']:
   co=node(t,'ShaderNodeNewGeometry',-1280,1035).outputs['Position']
   sc=.043 if key in ['Grass','Clover'] else .153
   field=noise(t,co,sc,5,-945,1050)
   tint=('758344','fff9c8') if key in ['Grass','Clover'] else ('999381','ffffff')
   fac=.53 if key in ['Grass','Clover'] else (.26 if key in ['Road','Concrete','Paver'] else .14)
   color=mix(t,color,ramp(t,field,*tint,-675,958),fac,-212,604,'MULTIPLY')
  if key=='Road':
   color=mix(t,color,(1.564,1.498,1.369,1),.97,-106,613,'MULTIPLY')
  if key=='SportOak':
   P['Coat Weight'].default_value=.512;P['Coat Roughness'].default_value=.215
  if key in ('ClothRed','WashedLinen','OatLinen'):P['Sheen Weight'].default_value=.226
  link(t,color,P['Base Color'])
  nm=node(t,'ShaderNodeNormalMap',-210,-312)
  nm.inputs['Strength'].default_value=.71 if key not in ['Deyi','Academy','Slate'] else .44
  link(t,reads['NormalGL'],nm.inputs['Color']);link(t,nm.outputs[0],P['Normal'])
  if key in ('Road','Paver','Concrete','MossPaver','Granite','Deck','MusicStone','WetSlate'):
   rainfall(t,P,key,nm,split,color)
  return m

 if key=='Boulder':
  co=node(t,'ShaderNodeNewGeometry',-1165,605).outputs['Position']
  field=noise(t,co,.64,6,-955,640)
  aa=noise(t,co,8.7,5,-933,280)
  bb=noise(t,co,83.,3,-939,-95)
  t0=mix(t,field,aa,.31,-704,569)
  t1=mix(t,t0,bb,.27,-498,467)
  mineral=ramp(t,t1,'332e28','a39685',-345,556,.357,.65)
  coord=node(t,'ShaderNodeVectorMath',-881,1028);coord.operation='SCALE'
  coord.inputs['Scale'].default_value=.169;link(t,co,coord.inputs[0])
  rock=node(t,'ShaderNodeTexImage',-614,1052)
  rock.image=tex(TX/'Granite'/'Granite_BaseColor.png');rock.projection='BOX';rock.projection_blend=.32
  link(t,coord.outputs[0],rock.inputs['Vector'])
  col=mix(t,rock.outputs[0],mineral,.33,-32,596)
  hf=mix(t,rock.outputs[0],t1,.28,-262,-18)
  link(t,col,P['Base Color'])
  bump=node(t,'ShaderNodeBump',-62,-73)
  bump.inputs['Strength'].default_value=.51;bump.inputs['Distance'].default_value=.039
  link(t,hf,bump.inputs['Height']);link(t,bump.outputs['Normal'],P['Normal'])
  P['Roughness'].default_value=.66;m.diffuse_color=lin('847972')
  return m
 if key in ['Water','WaterStill','Pond']:
  islake=key=='Water'
  color='254548' if islake else ('31453b' if key=='Pond' else '12211c')
  P['Base Color'].default_value=lin(color);m.diffuse_color=lin('416773')
  P['Roughness'].default_value=.074 if islake else (.083 if key=='Pond' else .022)
  if islake:day(P['Roughness'],'default_value',.074,.067,.038)
  P['Metallic'].default_value=.10 if islake else .23
  P['IOR'].default_value=1.333
  tc=node(t,'ShaderNodeNewGeometry',-1150,0)
  v=node(t,'ShaderNodeVectorMath',-940,0);v.operation='MULTIPLY';v.inputs[1].default_value=(.7,1.8,1)
  link(t,tc.outputs['Position'],v.inputs[0])
  a=noise(t,v.outputs[0],2.62,2,-728,350);b=noise(t,v.outputs[0],13.14,2,-728,0)
  f=mathop(t,'MULTIPLY',b,.126,-488,2)
  H=mathop(t,'ADD',a,f,-314,213)
  b1=node(t,'ShaderNodeBump',-90,10);link(t,H,b1.inputs['Height'])
  b1.inputs['Distance'].default_value=.022 if islake else .016
  b1.inputs['Strength'].default_value=.69 if islake else (.53 if key=='Pond' else .049)
  link(t,b1.outputs[0],P['Normal'])
  return m
 if key not in palette and key not in glow:print('UNKNOWN MATERIAL',key,flush=True)
 color,rough,metal=palette.get(key,('e6e2d5',.4,0))
 c=lin(color);m.diffuse_color=c
 P['Base Color'].default_value=c;P['Roughness'].default_value=rough;P['Metallic'].default_value=metal
 if key in glow:
  gc,d,e=glow[key];P['Emission Color'].default_value=lin(gc);day(P['Emission Strength'],'default_value',d,e,e*.96)
 if key=='CityGlass':
  # Floor-aligned fenestration, seeded per instance rather than one glowing band.
  tc=node(t,'ShaderNodeTexCoord',-1413,653,'住宅窗带')
  mul=node(t,'ShaderNodeVectorMath',-1198,790);mul.operation='MULTIPLY';mul.inputs[1].default_value=(1/4.04,.131,1/3.166)
  link(t,tc.outputs['Object'],mul.inputs[0])
  off=node(t,'ShaderNodeVectorMath',-1003,790);off.operation='ADD';off.inputs[1].default_value=(.5,.5,.017)
  link(t,mul.outputs[0],off.inputs[0])
  steps=node(t,'ShaderNodeVectorMath',-801,790);steps.operation='FLOOR';link(t,off.outputs[0],steps.inputs[0])
  obj=node(t,'ShaderNodeObjectInfo',-735,487)
  rnd=node(t,'ShaderNodeTexWhiteNoise',-539,771);rnd.noise_dimensions='4D'
  link(t,steps.outputs[0],rnd.inputs['Vector']);link(t,obj.outputs['Random'],rnd.inputs['W'])
  on=mathop(t,'GREATER_THAN',rnd.outputs[0],.842,-269,688)
  warm=ramp(t,rnd.outputs[0],'accdfa','ffbe78',-244,944,.86,.917)
  link(t,mix(t,(.0,.0,.0,1.),warm,on,-35,661),P['Emission Color'])
  day(P['Emission Strength'],'default_value',0.,.208,.182)
 if key in ('Ink','Cloth','Sienna','Jeans','PearlCloth','Skin','Khaki','Drape','BerryBag','RainUmbrella'):
  P['Specular IOR Level'].default_value=.192
  P['Sheen Weight'].default_value=.182
  P['Roughness'].default_value=.788
 if key in ('CatFur','Chick','ChickWing','ToyTeal'):
  P['Sheen Weight'].default_value=.428
  P['Sheen Roughness'].default_value=.71
  g=node(t,'ShaderNodeNewGeometry',-985,518).outputs['Position']
  a=noise(t,g,211.,2.56,-645,458)
  bump=node(t,'ShaderNodeBump',-188,52)
  bump.inputs['Strength'].default_value=.36;bump.inputs['Distance'].default_value=.0017
  link(t,a,bump.inputs['Height']);link(t,bump.outputs['Normal'],P['Normal'])
 if key=='Canvas':
  P['Sheen Weight'].default_value=.32
  tr=node(t,'ShaderNodeBsdfTranslucent',234,405);tr.inputs[0].default_value=c
  shader=node(t,'ShaderNodeMixShader',512,309);shader.inputs[0].default_value=.46
  link(t,p.outputs[0],shader.inputs[1]);link(t,tr.outputs[0],shader.inputs[2]);link(t,shader.outputs[0],out.inputs[0])
 if key in ('ClearStudy','Frost'):
  f=node(t,'ShaderNodeFresnel',-273,762)
  f.inputs[0].default_value=1.54
  per=mathop(t,'ADD',f.outputs[0],.453 if key=='Frost' else .059,61,654)
  trans=node(t,'ShaderNodeBsdfTransparent',231,442);trans.inputs[0].default_value=(.914,.965,.984,1)
  shader=node(t,'ShaderNodeMixShader',517,362)
  link(t,per,shader.inputs[0]);link(t,trans.outputs[0],shader.inputs[1]);link(t,p.outputs[0],shader.inputs[2]);link(t,shader.outputs[0],out.inputs[0])
 if key in ('GlassClear','GlazeAtrium'):
  f=node(t,'ShaderNodeFresnel',60,682);f.inputs[0].default_value=1.69
  fac=mathop(t,'MULTIPLY_ADD' if False else 'ADD',f.outputs[0],.235 if key=='GlazeAtrium' else .31,285,678)
  trans=node(t,'ShaderNodeBsdfTransparent',276,436);trans.inputs[0].default_value=(.844,.919,.989,1) if key=='GlazeAtrium' else (.67,.8,.88,1)
  shader=node(t,'ShaderNodeMixShader',508,389)
  link(t,fac,shader.inputs[0]);link(t,trans.outputs[0],shader.inputs[1]);link(t,p.outputs[0],shader.inputs[2]);link(t,shader.outputs[0],out.inputs[0])
 if key.startswith('Leaf') or key.startswith('Petal'):
  p.inputs['Specular IOR Level'].default_value=.24
  if key.startswith('Leaf') and key[4:].isdigit() and int(key[4:])>30:
   P['Emission Color'].default_value=c
   day(P['Emission Strength'],'default_value',.131,.004,.0005)
   m.cycles.emission_sampling='NONE'
  tr=node(t,'ShaderNodeBsdfTranslucent',234,405);tr.inputs[0].default_value=c
  shader=node(t,'ShaderNodeMixShader',512,309);shader.inputs[0].default_value=.24
  link(t,p.outputs[0],shader.inputs[1]);link(t,tr.outputs[0],shader.inputs[2]);link(t,shader.outputs[0],out.inputs[0])
 if key.startswith('Car') or key in ('BrakeLens','DarkLens'):
  P['Coat Weight'].default_value=.547
  P['Coat Roughness'].default_value=.07 if key in ['CarGlass','CarScreen'] else .123
 if key in ['Glass','Window','RoomGrey','RoomPale','RoomBlue','RoomDark','RoomWarm','CityWindow']:
  P['Coat Weight'].default_value=.29;P['Coat Roughness'].default_value=.083
  uv=node(t,'ShaderNodeTexCoord',-1640,250)
  img=node(t,'ShaderNodeTexImage',-1410,250,'64 种窗内明暗分布')
  img.image=tex(TX/'Glass'/'Opening_LightData_2K.png',True)
  link(t,uv.outputs['UV'],img.inputs[0])
  sep=node(t,'ShaderNodeSeparateColor',-1095,250)
  link(t,img.outputs['Color'],sep.inputs[0])
  lum,accent,albedo=sep.outputs[:3]
  # Roughness and transmission vary with the shade, ceiling light and furniture.
  shade=mathop(t,'MULTIPLY',albedo,1.48,-829,503)
  inside=mathop(t,'MULTIPLY',lum,1.84,-829,266)
  reflection=mix(t,shade,inside,.51,-605,486)
  color=mix(t,c,reflection,.82,-303,465,'MULTIPLY')
  link(t,color,P['Base Color'])
  if key in glow:
   strip=mathop(t,'MULTIPLY',accent,3.6,-805,-51)
   lit=mathop(t,'ADD',inside,strip,-577,117)
   link(t,mix(t,lin(gc),lit,1.,-286,139,'MULTIPLY'),P['Emission Color'])
 if key.startswith('Zz') and key in ('ZzRed','ZzBlue','ZzSilk'):
  if key!='ZzSilk':
   img=node(t,'ShaderNodeTexImage',-651,352,'旗面原图 · 未改色')
   img.image=tex(TX/'Seals'/(key+'.jpg'))
   img.extension='EXTEND'
   link(t,img.outputs[0],P['Base Color'])
  P['Sheen Weight'].default_value=.197
  P['Sheen Roughness'].default_value=.41
  co=node(t,'ShaderNodeNewGeometry',-980,-241).outputs['Position']
  grain=noise(t,co,681.,2,-684,-258)
  relief=node(t,'ShaderNodeBump',-191,-248);relief.inputs['Distance'].default_value=.00064
  relief.inputs['Strength'].default_value=.26
  link(t,grain,relief.inputs['Height']);link(t,relief.outputs[0],P['Normal'])
 if key=='Marking':
  # Antialiased islands of road paint. The exposed substrate follows the road scan.
  co=node(t,'ShaderNodeNewGeometry',-1211,587).outputs['Position']
  low=noise(t,co,2.31,4,-909,719)
  high=noise(t,co,34.77,4,-917,392)
  islands=mix(t,low,high,.46,-676,594)
  color=ramp(t,islands,'605d59','dfddce',-491,559,.394,.491)
  link(t,color,P['Base Color'])
  cut=ramp(t,islands,'040302','ffffff',-496,272,.388,.439)
  clear=node(t,'ShaderNodeBsdfTransparent',284,382)
  shader=node(t,'ShaderNodeMixShader',524,284)
  link(t,cut,shader.inputs[0]);link(t,clear.outputs[0],shader.inputs[1]);link(t,p.outputs[0],shader.inputs[2]);link(t,shader.outputs[0],out.inputs[0])
 if key in ['TreePaint','Backdrop','Pitch0','Pitch1','Earth','Shore','Dirt','RoofGarden','StoneBorder','Soil','Tarmac','Loam','BrickGrey','BrickCool','BrickDark']:
  g=node(t,'ShaderNodeNewGeometry',-1180,136).outputs['Position']
  a=noise(t,g,.025 if key=='Backdrop' else .51,7,-920,459)
  b=noise(t,g,.18 if key=='Backdrop' else 7.5,4,-920,21)
  if key=='Backdrop':
   mixf=mix(t,a,b,.18,-680,320)
   # Georeferenced land cover outside the campus. Cartographic background.
   pv=node(t,'ShaderNodeVectorMath',-1118,848);pv.operation='SCALE';pv.inputs['Scale'].default_value=1/8192
   link(t,g,pv.inputs[0])
   uv=node(t,'ShaderNodeVectorMath',-906,867);uv.operation='ADD';uv.inputs[1].default_value=(.5,.5,0)
   link(t,pv.outputs[0],uv.inputs[0])
   site=node(t,'ShaderNodeTexImage',-672,861,'区域地表 · OSM');site.extension='EXTEND'
   site.image=tex(TX/'Site'/'Regional_Colour_4K.png');link(t,uv.outputs[0],site.inputs[0])
   forest=ramp(t,mixf,'24372e','597048',-451,358,.29,.73)
   ink=mix(t,site.outputs[0],forest,.25,-187,441)
   link(t,ink,P['Base Color'])
  elif key=='TreePaint':
   flake=noise(t,g,42.,5,-912,-355)
   br=mix(t,b,flake,.54,-645,68)
   pcolor=ramp(t,br,'66594d','e7e5dc',-431,320,.364,.463)
   link(t,mix(t,pcolor,a,.247,-132,433,'MULTIPLY'),P['Base Color'])
   b=br
  else:
   color=mix(t,c,a,.38,-613,292,'MULTIPLY')
   link(t,mix(t,color,b,.24,-287,312,'MULTIPLY'),P['Base Color'])
  bump=node(t,'ShaderNodeBump',-136,-118);bump.inputs['Distance'].default_value=.15 if key=='Backdrop' else (.05 if key=='TreePaint' else .013)
  bump.inputs['Strength'].default_value=.4
  link(t,b,bump.inputs['Height']);link(t,bump.outputs[0],P['Normal'])
 return m
def world(s):
 wr=bpy.data.worlds.new('浦口 · 昼昏夜 HDRI')
 wr.use_nodes=True;t=wr.node_tree;t.nodes.clear()
 co=node(t,'ShaderNodeTexCoord',-1450,200).outputs['Generated']
 bg=node(t,'ShaderNodeBackground',250,235)
 envs=[]
 for i,(nm,source_sun,asp,intensity,maximum) in enumerate([
  ('kloofendal_38d_partly_cloudy_puresky',-35.86,-84,1.04,4.35),
  ('qwantani_sunset_puresky',-35.95,-206.,.201,27.8),
  ('qwantani_dusk_2_puresky',-37.35,-218.,.069,4.0),
  ('kloofendal_43d_clear_puresky',-36.12,-78.,.96,3.8),
  ('qwantani_dusk_2_puresky',-37.35,153.,.099,9.48),
  ('kloofendal_overcast_puresky',-38.65,-87.5,.82,5.6)]):
  y=710-i*450
  r=node(t,'ShaderNodeVectorRotate',-1204,y);r.rotation_type='Z_AXIS'
  r.inputs['Angle'].default_value=radians(source_sun-asp);link(t,co,r.inputs[0])
  h=node(t,'ShaderNodeTexEnvironment',-970,y,['日景天空','晚霞','蓝调天空','晴空','深暮晚霞','阴天漫射'][i])
  h.image=tex(TX/'Sky'/(nm+'_4k.hdr'));link(t,r.outputs[0],h.inputs[0])
  limit=node(t,'ShaderNodeVectorMath',-654,y,'太阳由 Sun 补光');limit.operation='MINIMUM'
  limit.inputs[1].default_value=(maximum,)*3
  link(t,h.outputs[0],limit.inputs[0])
  scale=node(t,'ShaderNodeVectorMath',-447,y);scale.operation='SCALE'
  scale.inputs['Scale'].default_value=intensity;link(t,limit.outputs[0],scale.inputs[0])
  tint=node(t,'ShaderNodeVectorMath',-249,y);tint.operation='MULTIPLY'
  tint.inputs[1].default_value=[(.58,.91,1.42),(1.19,.672,.68),(.43,.69,1.25),(.488,.808,1.38),(1.53,.674,.635),(1.13,1.066,.966)][i]
  link(t,scale.outputs[0],tint.inputs[0]);envs.append(tint.outputs[0])
 bluesky=node(t,'ShaderNodeValue',-405,1038,'晴空占比')
 fire=node(t,'ShaderNodeValue',-589,-1431,'深暮 · 暖色天空')
 setkeys(fire.outputs[0],'default_value',{1:0.,86:0.,87:1.,89:1.,90:.46,91:0.,115:0.,116:.689,117:.181,118:.917,119:.878,120:0.})
 envs[1]=mix(t,envs[1],envs[4],fire.outputs[0],-233,-1230)
 setkeys(bluesky.outputs[0],'default_value',{1:.39,2:.49,3:.68,4:.55,5:.62,6:.77,7:.71,8:.52,9:.51,10:.58,31:.24,32:.81,33:.72,34:.82,35:.61,39:.52,48:.592,59:.56,60:.959,61:.952,62:0.,63:0.,64:.77,65:.62,66:.579,73:.6,82:.643,86:.715,96:.199,97:.349,98:0.,99:.537,108:.541,109:.167,110:.149,111:.148,112:.618})
 envs[0]=mix(t,envs[0],envs[3],bluesky.outputs[0],-251,893)
 k=node(t,'ShaderNodeValue',-398,962,'日→昏');day(k.outputs[0],'default_value')
 k2=node(t,'ShaderNodeValue',-353,-496,'昏→夜');day(k2.outputs[0],'default_value',0,0,1)
 rays=node(t,'ShaderNodeLightPath',-410,-933,'天空可见度与地表散射')
 bounce=node(t,'ShaderNodeVectorMath',-124,948,'天空散射 · 色温平衡')
 bounce.operation='MULTIPLY';bounce.inputs[1].default_value=(1.68,1.23,.904)
 link(t,envs[0],bounce.inputs[0])
 skylight=mix(t,envs[0],bounce.outputs[0],rays.outputs['Is Diffuse Ray'],17,744)
 overcast=node(t,'ShaderNodeValue',-420,1365,'阴天 · 云量')
 setkeys(overcast.outputs[0],'default_value',{1:0.,61:0.,62:.962,63:.982,64:0.,97:0.,98:.951,99:0.,104:0.,105:.203,106:.103,107:.996,108:0.,109:.158,110:0.})
 skylight=mix(t,skylight,envs[5],overcast.outputs[0],46,648)
 link(t,mix(t,mix(t,skylight,envs[1],k.outputs[0],-210,531),envs[2],k2.outputs[0],12,232),bg.inputs['Color'])
 cam=mathop(t,'MULTIPLY',k2.outputs[0],rays.outputs['Is Camera Ray'],-184,-682)
 cf=mathop(t,'MULTIPLY',cam,.31,33,-526)
 link(t,mathop(t,'SUBTRACT',1.,cf,193,-214),bg.inputs['Strength'])
 output=node(t,'ShaderNodeOutputWorld',510,230);link(t,bg.outputs[0],output.inputs[0])
 s.world=wr


def rainfall(t,P,key,nm,split,color):
 # Frame 29 alone has a wet pavement. Coherent pools cover texture seams
 # using position rather than object-space generated coordinates.
 state=node(t,'ShaderNodeValue',-1223,1693,'降雨量 · 雨夜')
 setkeys(state.outputs[0],'default_value',{1:0.,28:0.,29:1.,30:0.,200:0.})
 isroad=key=='Road'
 co=node(t,'ShaderNodeNewGeometry',-1747,1344).outputs['Position']
 puddles=noise(t,co,.691 if isroad else 1.119,5,-1476,1469)
 grit=noise(t,co,5.71,4,-1497,1132)
 blend=mix(t,puddles,grit,.136,-1115,1437)
 wet=ramp(t,blend,'595959','ffffff',-856,1343,.408,.616)
 fac=mathop(t,'MULTIPLY',wet,state.outputs[0],-534,1307)
 # A darkening base, a thin clear water layer and near-flat normals in the pools.
 stain=mathop(t,'MULTIPLY',state.outputs[0],.439,-397,1709)
 dark=mix(t,color,(.213,.274,.334,1),stain,-78,1630,'MULTIPLY')
 link(t,dark,P['Base Color'])
 rough=mix(t,split.outputs[1],(.085,.085,.085,1),fac,-114,1094)
 link(t,rough,P['Roughness'])
 power=mathop(t,'MULTIPLY',fac,.981 if isroad else .736,72,1257)
 weight=mathop(t,'MULTIPLY',state.outputs[0],.542,130,1409)
 layer=mathop(t,'ADD',weight,mathop(t,'MULTIPLY',power,.452,194,1578),402,1349)
 link(t,layer,P['Coat Weight']);P['Coat IOR'].default_value=1.333
 gloss=mathop(t,'SUBTRACT',.339,mathop(t,'MULTIPLY',fac,.324,431,1596),628,1439)
 link(t,gloss,P['Coat Roughness'])
 r0=node(t,'ShaderNodeNewGeometry',-713,-778)
 normal=mix(t,nm.outputs[0],r0.outputs['Normal'],fac,-256,-732)
 n=node(t,'ShaderNodeVectorMath',42,-863,'积水面的法线')
 n.operation='NORMALIZE';link(t,normal,n.inputs[0]);link(t,n.outputs[0],P['Coat Normal'])
 # Keep the fine normal scan present on dry portions of the same tile.
 link(t,n.outputs[0],P['Normal'])

