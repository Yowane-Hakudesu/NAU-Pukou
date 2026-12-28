"""Export independent, aligned glTF levels. Default 1K runtime textures. --tex 0
uses the original 2K and 4K PBR images. All levels are static/instanced data.
This module only reads neutral archives, never executes embedded expressions.
"""
from exchange import *
import argparse,collections,csv,gzip,time
from itertools import groupby
OUT=ROOT/'Game'
LEVELS={
 'Campus':('geometry','浦口校区 · 建筑地形水系'),
 'Props':('geometry','浦口校区 · 场地部件'),
 'Actors':('geometry','浦口校区 · 车辆和人物'),
 'Trees':('geometry','浦口校区 · 校内植被'),
 'Horizon':('geometry','浦口校区 · 校外近远景'),
 'Deyi':('study','得一楼 · 五层阅览区'),
 'Arena':('arena','体育馆 · 球场'),
 'Ceremony':('arena','体育馆 · 典礼'),
 'Classroom':('classroom','课间 · 教室样间'),
 'QinS':('qinroom','沁园 · 上下铺四人间'),
 'QinN1':('qinroom','沁园 · 北侧三人间'),
 'QinN2':('qinroom','沁园 · 北侧四人间'),
 'Qin13':('qinroom','沁园 · 13、14 栋南侧'),
 'Qin10':('qinroom','沁园 · 中走梯四人间')}
ROOM={'QinS':'S','QinN1':'N1','QinN2':'N2','Qin13':'Q13','Qin10':'Q10'}
def isplant(k):
 return k.startswith(('wood','ridge','avenue','brush','willow','conifer','tree_','crown','palm','fan_palm','shrub','topiary','meadow','salvia','flower','shortgrass','bamboo','orchard','lotus','rush','reed','taxodium','garden'))
def actor(k):
 return k.startswith(('walker','car')) or k in ['campusvan','bike']
def inst_level(k,g):
 if g.startswith('back'):return 'Horizon'
 if actor(k):return 'Actors'
 if g.startswith('plants') or isplant(k):return 'Trees'
 return 'Props'
def geom_level(h):
 g=h['group']
 if g.startswith(('water/实拍推定','future','proto','proxy')):return None
 if g.startswith('back'):return 'Horizon'
 if g.startswith('street'):return 'Props'
 if g.startswith('plants'):return 'Trees'
 return 'Campus'
class Level:
 def __init__(self,name,size,path=OUT):
  self.name=name;self.path=path
  self.id,title=LEVELS[name];self.a=a=Archive(self.id+'.nau')
  self.out=o=GLB(title,size)
  self.x=0
  if name in ROOM:self.x=a.sites[ROOM[name]]['x']
  self.o={h['name']:h for h in a.objects if h['group']=='proto'}
  self.inst_count=0
 def group_name(self,group):
  name,sep,tail=group.partition('/')
  return self.a.scene['groups'].get(name,name)+sep+tail
 def visible(self,group):
  root=group.split('/')[0]
  if root in ('view','proto','outside','proxy','future'):return False
  if self.name in ROOM:return root in (ROOM[self.name],'ceil')
  if self.name=='Arena' and root=='event':return False
  if self.name=='Ceremony' and root=='hoop':return False
  return True
 def export_meshes(self):
  a=self.a;o=self.out;relative=self.x
  for h in a.objects:
   if not self.visible(h['group']):continue
   if self.id=='geometry' and geom_level(h)!=self.name:continue
   x,y,z,angle=h['frame']
   if self.id=='qinroom' and abs(x-relative)>6:continue
   group=self.group_name(h['group'])
   code=h.get('code')
   extras={'source_layer':h['group']}
   if code:
    site=a.sites[code]
    group+='/'+code+'  '+site['label']
    extras.update(NAU_ID=code,confidence=site['evidence'],nameZh=site['label'])
   mesh=o.mesh(h['name'],faces(a,h,duplex=True),extras)
   if mesh is None:continue
   o.node(h['name'],mesh,o.category(group),**transform(x-relative,y,z,math.radians(angle)),extras=extras)
 def export_words(self):
  codes=self.a.scene['texts']
  if not codes:return
  path=SRC/(self.id+'_signs.npz')
  if not path.is_file():raise RuntimeError('Run index_blend.py on each model before GLB export: '+path.name)
  with np.load(path)as data:
   for i,d in enumerate(codes):
    group=d['group']
    if not self.visible(group):continue
    if self.id=='geometry' and self.name!=geom_level({'group':group}):continue
    name='字 · '+d['body']
    v,T=data['p'+str(i)],data['t'+str(i)]
    x,y,z=d['p']
    mesh=self.out.mesh(name,artwork(d,v-np.asarray(d['p'],'f'),T))
    if mesh!=None:self.out.node(name,mesh,self.out.category(self.group_name(group)+'/铭牌'),**transform(x-self.x,y,z),extras={'text':d['body']})
 def place(self,k,g,points):
  a=self.a;o=self.out
  compact=self.name in ('Trees','Horizon') and isplant(k)
  if k not in o.proto:
   if compact:
    from foliage_lod import canopy
    iterator=canopy(k,self.o.get(k),a,self.name=='Horizon')
   else:iterator=faces(a,self.o[k])
   mesh=o.mesh(k,iterator,{'prototype':k})
   if mesh is None:raise ValueError(k)
   o.proto[k]=mesh
  mesh=o.proto[k]
  par=o.category(self.group_name(g)+'/实例/'+k)
  count=len(points);self.inst_count+=count
  if compact and count>15:
   # Tile the buffers in the same cells used by the offline viewer. Editors
   # that do not implement GPU instancing can load the CSV placement table.
   o.instanced=True
   byzone=collections.defaultdict(list)
   size=384. if self.name=='Trees' else 1024.
   for p in points:byzone[math.floor(p[0]/size),math.floor(p[1]/size)].append(p)
   for tile,pts in byzone.items():
    q=np.asarray(pts,dtype='f')
    t=convert(q[:,:3]);s=q[:,[3,5,4]]
    r=np.zeros((len(q),4),'f');r[:,1]=np.sin(.5*q[:,6]);r[:,3]=np.cos(.5*q[:,6])
    attributes=dict(TRANSLATION=o.attribute(t,gpu=True,pos=True),ROTATION=o.attribute(r,gpu=True),SCALE=o.attribute(s,gpu=True))
    n=o.node(k+'@%d,%d'%tile,mesh,par,extensions={'EXT_mesh_gpu_instancing':dict(attributes=attributes)})
    o.displayed+=(len(q)-1)*o.stats[mesh]
  else:
   for i,pt in enumerate(points):
    x,y,z,sx,sy,sz,yaw,*tilt=pt
    o.node(k+'_%04d'%i,mesh,par,**transform(x-self.x,y,z,yaw,(sx,sy,sz),tilt or (0,0)))
 def export_placements(self):
  for k,g,p in self.a.scene['instances']:
   if not self.visible(g) or not p:continue
   if self.id=='geometry' and inst_level(k,g)!=self.name:continue
   self.place(k,g,p)
 def build(self):
  t=time.monotonic()
  print('Begin',self.name,flush=True)
  self.export_meshes();self.export_words();self.export_placements()
  self.a.file.close();res=self.out.finish(self.path/(self.name+'.glb'))
  res['texture_limit']=self.out.tex;res['placements']=self.inst_count
  res['archive']=self.id+'.nau'
  res['local_origin_enu']=[self.x,0,0]
  res['title']=self.out.title
  print(round(time.monotonic()-t,2),'s',flush=True)
  return res
def put(path,data):
 path.write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False),encoding='utf-8')
def csv_write(path,header,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header)
  for r in rows:w.writerow([round(x,7) if isinstance(x,float) else x for x in r])
def meta(path=OUT):
 dst=path/'Metadata';dst.mkdir(exist_ok=True,parents=True)
 sources=list(dict.fromkeys(x[0] for x in LEVELS.values()))
 cameras=[];lights={}
 for source in sources:
  a=Archive(source+'.nau')
  # Transform columns in the CSV are Blender ENU in metres and degrees,
  # with the base at z. Keep local offsets for the five exported dorm rooms.
  csv_write(dst/(source+'_boxes.csv'),['name','x_E','y_N','base_z','width_x','depth_y','height','yaw_deg'],a.scene['colliders'])
  lights[source]=a.scene['lights']
  pr=SRC/(source+'_verified.json')
  if pr.exists():
   data=json.loads(pr.read_text(encoding='utf8'))
   for m in data['cameras']:
    cameras.append([data['file'],m['frame'],m['title'],*m['position'],*m['target'],m['projection'],m['lens_mm'],m.get('width',''),m['exposure']])
  if source=='geometry':
   matlist=json.loads((TX/'materials.json').read_text(encoding='utf8'))
   put(dst/'pbr.json', {k:{**d,'paths':{ch:'../../Textures/'+k+'/'+k+'_'+ch+'.png'for ch in ['BaseColor','ORM','NormalGL','Height']}}for k,d in matlist.items()})
   csv_write(dst/'instances.csv',['asset','layer','file','x_E','y_N','base_z','sx','sy','sz','yaw_rad','pitch_x_rad','roll_y_rad'],([k,g,inst_level(k,g)+'.glb',*r[:7],*(r[7:]or (0,0))]for k,g,pts in a.scene['instances']for r in pts))
   cols=['code','label','group','x','y','z','angle','levels','width','depth','height','evidence','note']
   csv_write(dst/'sites.csv',cols,([j.get(col,'')for col in cols]for j in a.scene['manifest']))
  a.file.close()
 put(dst/'lights.json',lights)
 csv_write(dst/'cameras.csv',['blend','frame','title','eye_E','eye_N','eye_Z','target_E','target_N','target_Z','projection','lens_mm','ortho_width_m','exposure'],cameras)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--tex',default=1024,type=int,help='PBR preview dimension, 0 for native textures')
 p.add_argument('--output',type=Path,default=OUT)
 p.add_argument('levels',nargs='*')
 args=p.parse_args()
 folder=args.output.resolve();folder.mkdir(parents=True,exist_ok=True)
 levels=args.levels or list(LEVELS)
 if any(level not in LEVELS and level!='Metadata'for level in levels):p.error('Valid levels: '+', '.join(LEVELS)+', Metadata')
 f=folder/'levels.json'
 results=json.loads(f.read_text(encoding='utf8')) if f.exists()else {}
 for name in levels:
  if name=='Metadata':continue
  results[name]=Level(name,args.tex,folder).build()
  put(f,{k:results[k] for k in LEVELS if k in results})
 if 'Metadata' in levels or not args.levels:meta(folder)
if __name__=='__main__':main()
