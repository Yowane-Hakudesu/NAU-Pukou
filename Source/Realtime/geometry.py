"""Group campus geometry by material pass, visibility range, and locality.
Inputs are the same validated .glb files as in Game/, in the same coordinate frame.
"""
from campus_io import *
WALK=['Deyi','Arena','Ceremony','Classroom','QinS','QinN1','QinN2','Qin10','Qin13']
def categorize(k,C):
 if k in WET:return 'water'
 if k in ('ZzRed','ZzBlue','ZzSilk'):return 'silk'
 if k in PANES:return 'glass'
 if C is not None:return 'color'
 if k=='Backdrop':return 'hill'
 return 'stone'
def cell(P,s):
 c=np.floor(P[:,[0,2]]/s).astype('i')
 return c[:,0]+c[:,1]*1024
def group(idxs):
 if len(idxs)<2 or idxs.min()==idxs.max():
  yield int(idxs[0]),slice(None)
  return
 a=np.argsort(idxs,kind='stable')
 for ii in np.split(a,np.flatnonzero(np.diff(idxs[a]))+1):
  yield int(idxs[ii[0]]),ii
def water(w,label,part,index):
 p,n,u,v,f=part
 if np.ptp(p[:,1])>.001:
  face=n[f].mean(axis=1)[:,1]>.61
  if face.any():p,n,u,v,f=cut(p,n,u,v,f[face])
 lo=p.min(0);hi=p.max(0)
 h=float(hi[1])
 meta={'height':h,'min':lo.tolist(),'max':hi.tolist(),'type':index}
 from water_grid import lake_grid
 mesh,details=lake_grid(label,p,f,index,h)
 meta.update(details)
 w.mesh(label,mesh,'water',0,casts=False,layer=2,meta=meta)
def distance(setname,key):
 if setname in WALK:return 0
 if key.startswith('walker'):return 143
 if key.startswith('car')or key=='campusvan':return 227 if setname=='Actors'else 171
 if key.startswith('litter'):return 38
 if key.startswith(('ridge','district','context','wood')):return 0
 if key.startswith(('cover','bin','bollard','bench')):return 172
 if key.startswith('bike'):return 128
 if key.startswith(('skySeat','hoops','streetpole','pathpole','rail','tennis','nauPole')):return 459
 if '小白猫'in key:return 68
 if '细部'in key:return 150
 return 298 if setname=='Props' else 0
def color_part(p,n,u,c,f):
 # RGB are linear vertex colors, no conversion to/from sRGB.
 return p,n,c[:,:2].astype('f')/255.,c[:,2:4].astype('f')/255.,f
def visibility_layer(k,shader,source):
 # Keep these shells independent so windows of the indoor reconstructions
 # open onto the actual campus. Nearby props and terrain share their world.
 if source=='Campus' and shader not in ('water','hill'):
  if k.startswith('得一 · ') and '铺地' not in k:return 2048
  for pos,tag in enumerate(('体育健身中心 · S-12','竞慧西楼 · T-06','沁园 · 宿舍 09 · D-Q09','沁园 · 宿舍 10 · D-Q10','沁园 · 宿舍 11 · D-Q11')):
   if k==tag:return 4096<<pos
 if k.startswith('walker'):return 4
 if source=='Horizon':return 8
 if source in WALK:return 16
 if k.startswith('litter'):return 32
 return 1
def emit_grouped(w,tasks,extra):
 for (shader,kcell,dist,layer,casts),items in sorted(tasks.items()):
  prefix={'stone':'ground','glass':'glazing'}.get(shader,shader)
  name=prefix+'_'+str(kcell)
  w.mesh(name,batch(items),shader,dist,casts=casts,layer=layer)
 for j,name,t in extra:w.place(j,name,t)
def level(key):
 a=Glb(key)
 w=AssetWriter(key)
 baked=TMP/(key+'_ao.npy')
 data=np.load(baked,mmap_mode='r')if baked.exists()else None
 at=0
 tasks=defaultdict(list);extra=[]
 for i,m in enumerate(a.meshes):
  label=m['name'];T=a.poses(i)
  if key=='Horizon' and label.startswith(('ridge','wood')):continue
  use_template=len(T)>1
  single=not use_template
  local=defaultdict(list)
  for k,p,n,u,f,c in a.parts(i,None if use_template else T[0]):
   shader=categorize(k,c)
   ao=.96
   if single and data is not None and shader not in ('water','glass'):
    ao=data[at:at+len(p)]
    at+=len(p)
   if key in WALK and k=='ArenaWin':
    # The original matte diffuser is for studio lighting in the offline
    # interior file. The apertures are open to the 3D campus in-engine.
    if key=='Classroom':continue
    k='ClearStudy';shader='glass'
   if label.startswith('南门 · 三旗台') and k in ('Flag','PetalGold'):
    shader='silk'
    # Preserve the original outline, using a smooth field across the cloth.
    q=(p[:,0]-p[:,2])*.70710678-3.25
    t=np.clip(-q/3.11,0.,1.)
    phase=8*t+np.clip((15.93-p[:,1]-.24*t*t)/2.07,0.,1.)*.63
    grad=(.32*(np.sin(phase)+8*t*np.cos(phase))+.04)/3.11
    s=np.column_stack((.7071*(1.-grad),-.097*t*np.cos(phase),.7071*(1.+grad)))
    n=(s/np.linalg.norm(s,axis=1,keepdims=True)).astype('f')
    if k=='PetalGold':f=f[:,::-1]
    b=p.copy()
    b[:,[0,2]]-=.02263 if k=='PetalGold' else .00354
    p,n,u,ao,f=(np.vstack((p,b)),np.vstack((n,-n)),np.vstack((u,u)),
      np.tile(np.broadcast_to(ao,(len(p),)),2),np.vstack((f,f[:,::-1]+len(p))))
   if key=='Campus' and label=='浦口校区 · 整地地表':
    from littoral import bank_field
    u=bank_field(p)
    shader='bank'
   chunk=color_part(p,n,u,c,f) if c is not None else (p,n,u,value(k,len(p),ao),f)
   if shader=='water':
    water(w,label,chunk,k)
    continue
   dist=distance(key,label)
   lid=visibility_layer(label,shader,key)
   casts=shader!='glass'and not label.startswith('litter')and shader!='hill'
   if use_template:
    local[shader,dist,lid,casts].append(chunk)
   else:
    s=121. if key=='Campus' else 1130. if key=='Horizon' else 21. if key in WALK else 93.
    lo=p.min(0);hi=p.max(0)
    if (hi-lo)[[0,2]].max()<s*.966 or len(f)<200:
     idx=int(cell(((lo+hi)*.5)[None,:],s)[0])
     tasks[shader,idx,dist,lid,casts].append(chunk)
    else:
     for idx,ix in group(cell(p[f].mean(axis=1),s)):
      tasks[shader,idx,dist,lid,casts].append(cut(*chunk[:-1],f[ix]))
  for (shader,dist,lid,casts),items in local.items():
   inst=w.mesh(label,batch(items),shader,dist,True,casts=casts,layer=lid)
   s=135. if dist else 402. if key=='Horizon' else 19. if key in WALK else 200.
   if label.startswith('car'):s=76.
   for j,ix in group(cell(T[:,:,3],s)):
    extra.append((inst,label+'_'+str(j),T[ix]))
 if data is not None:assert at==len(data),(at,len(data))
 emit_grouped(w,tasks,extra)
 w.done()
def meta():
 for path in ['CampusMap.png','CampusMap.json','Ground.r16','Reachable.png','Surface.png','lakes.json','places.json']:
  shutil.copyfile(NAV/path,OUT/path)
 shutil.copyfile(GAME/'Metadata'/'lights.json',OUT/'lights.json')
 paths=json.loads((NAV/'lakes.json').read_bytes())
 print(len(paths),'lakes',flush=True)
if __name__=='__main__':
 for i in sys.argv[1:] or ['meta','Campus','Props','Actors','Horizon']:
  if i=='meta':meta()
  elif i=='inside':
   for k in WALK:level(k);gc.collect()
  else:level(i)
  gc.collect()

