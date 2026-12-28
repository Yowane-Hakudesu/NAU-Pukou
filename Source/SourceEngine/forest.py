"""Clustered tree impostors. Film-transparent bakes from Blender, with a
separate overflight projection and volume on the most prominent trunks.
"""
from compile_models import *
from collections import defaultdict
FOL=DEV/'foliage'
KEYSET=['tree_A','tree_B','crown0','crown1','crown2','wood0','wood4','conifer','willow','taxodium','palm','fan_palm','shrubB','shrubC','shrubL','brush1']
TABLE=json.loads((FOL/'bounds.json').read_text())
def first(k):
 if k in KEYSET:return k
 if k.startswith(('ridge','wood')):return ['wood0','wood4','tree_B','tree_A','crown2','crown1'][int(k[-1])%6]
 if k.startswith('avenue'):return 'crown'+k[-1]
 if k.startswith(('brush','shrub')):return KEYSET[12+int(k[-1])%4]
 if k in ('garden','orchardFruit'):return 'crown0'
 if k=='topiary':return 'topiary'
 return None
def bake():
 for view,name in [('side','canopy'),('top','crown_top')]:
  img=np.zeros((2048,2048,4),'B')
  for j,key in enumerate(KEYSET):
   cluster=FOL/(key+'_hedge_'+view+'.png')
   src=Image.open(cluster if cluster.exists()else FOL/(key+'_'+view+'.png')).convert('RGBA')
   tile=np.array(src.resize((512,512),Image.Resampling.LANCZOS))
   # Dilate only the colour at fully transparent texels to suppress dark fringes.
   a=tile[:,:,3]
   clear=a<15
   for i in range(3):
    v=tile[:,:,i]
    v[clear]=cv2.dilate(v,np.ones((5,5),'B'))[clear]
   # Preserve thin branches under anisotropic filtering.
   tile[:,:,3]=np.clip(a.astype('f')*1.34,0.,255.).astype('B')
   img[j//4*512:(j//4+1)*512,j%4*512:(j%4+1)*512]=tile
  flat(name,img,surface='foliage',alpha=True,extra={'$alphatest':1,'$alphatestreference':'.325','$allowalphatocoverage':1})
  Image.fromarray(img).save(DEV/(name+'.png'))
 bark=np.array(pbrbase('Bark').resize((512,1024),Image.Resampling.LANCZOS)).astype('f')
 shade=np.linspace(0,2*math.pi,512)
 bark*=(.802+.328*np.cos(shade))[None,:,None]
 bark[-247:]=np.clip((bark[-247:]*.653+np.array([132,138,133])),0,255)
 flat('stem',np.clip(bark,0.,255.).astype('B'),surface='wood')
def card_mesh(key,near=False):
 specimen=key=='topiary'
 slot=KEYSET.index(key)if not specimen else 0
 cx,cy,cz=TABLE[key]['center'];L=TABLE[key]['span'];r=L*.5
 lo,hi=TABLE[key]['low'][2],TABLE[key]['high'][2]
 bush=key.startswith(('shrub','brush')) or specimen
 coords=[];uv=[];mat=[]
 def face(name,p,q):
  order=((0,1,2),(2,3,0)) if len(p)==4 else ((0,1,2),)
  for t in order:
   coords.append([p[j] for j in t])
   if specimen:
    name='garden_ball_'+('side'if name=='canopy'else'top')
    uv.append([q[j]for j in t])
   elif name=='stem':uv.append([q[j]for j in t])
   else:uv.append([[(slot%4+.002+.996*q[j][0])/4,1.-(slot//4+.002+.996*(1-q[j][1]))/4]for j in t])
   mat.append(NAMES.index(name))
 count=3 if near or bush else 2
 for j in range(count):
  theta=j*np.pi/count
  mx,my=np.cos(theta),np.sin(theta)
  # Crop the billboard trunk where an actual stem is rendered.
  base=0. if not near or bush else np.clip((.24*(hi-lo)+lo-cz)/L+.5,0.,.474)
  pt=lambda u,v:((cx+(u-.5)*L)*mx,(cx+(u-.5)*L)*my,cz+(v-.5)*L)
  U=[(0,base),(1,base),(1,1),(0,1)]
  face('canopy',[pt(*u) for u in U],U)
 # A shallow four-sided crown projects the zenith view for a climbing camera.
 bound=[(0.,0.),(1.,0.),(1.,1.),(0.,1.)]
 for j in range(4):
  U=[bound[j],bound[(j+1)%4],(.5,.5)]
  face('crown_top',[(cx+(u-.5)*L,cy+(v-.5)*L,lo+(hi-lo)*(.947 if i==2 else .488))for i,(u,v)in enumerate(U)],U)
 if near and not bush:
  radius=.018*(hi-lo)
  for j in range(5):
   def p(t,v):
    w=(1.16-.55*v)*radius
    return (w*math.cos(t*math.tau)+v*cx*.35,w*math.sin(t*math.tau),lo+(hi-lo)*(v*.62-.052))
   U=[(j/5,0),((j+1)/5,0),((j+1)/5,1),(j/5,1)]
   face('stem',[p(*u)for u in U],U)
 return np.array(coords,'f'),np.array(uv,'f'),np.array(mat,'i')
def plant_frames(scene):
 surface=np.array(Image.open(NAV/'Surface.png'))
 road=((surface>1)&(surface<=6)).astype('B')
 near=cv2.dilate(road,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))
 variants=defaultdict(list)
 for k,g,pts in scene.scene['instances']:
  key=first(k)
  if key==None:continue
  for p in pts:
   x,y,z,sx,sy,sz,a=p
   if max(abs(x-E0),abs(y-N0))>=R/HU-9.:continue
   if k=='topiary' and abs(sx-2.47)<.0001 and abs(sz-2.05)<.0001:continue
   if k.startswith('ridge'):sx*=1.11;sy*=1.11
   if k.startswith('wood') and key=='tree_B':sx*=1.28;sy*=1.28
   close=bool((near[round(2048-y*2),round(2048+x*2)] or key in ['tree_A','tree_B','willow','taxodium'])and not k.startswith(('ridge','shrub','brush','topiary')))
   variants[(key,close,k.startswith(('shrub','brush','topiary')))].append((x,y,z,sx,sy,sz,a))
 return variants
def build():
 from boxwood import nursery,library_pair
 nursery(FOL)
 scene=World()
 frames=plant_frames(scene)
 buckets=defaultdict(list)
 print('trees',sum(len(p)for p in frames.values()),flush=True)
 for (k,near,bush),items in frames.items():
  T,uv,J=card_mesh(k,near)
  batch=np.asarray(items,'f');X,Y,Z=batch[:,:3].T
  floor=scene.surface(X,Y)
  # Avoid sinking planters, while preserving firm terrain contact on slopes.
  ground=(np.abs(floor-Z)<.59 if bush else np.abs(floor-Z)<1.45)
  batch[ground,2]=floor[ground]-(.055 if bush else .02)
  cells=np.floor((batch[:,:2]-ORIENT[:2])/(133. if bush else 122.)).astype('i')
  ids=cells[:,0]+cells[:,1]*128
  for j in np.unique(ids):
   p=batch[ids==j]
   n=len(p)
   c=np.cos(p[:,6,None,None]);s=np.sin(p[:,6,None,None])
   V=T[None,:,:,:]*p[:,None,None,3:6]
   X,Y=V[:,:,:,0].copy(),V[:,:,:,1].copy()
   V[:,:,:,0]=X*c-Y*s;V[:,:,:,1]=Y*c+X*s
   V+=p[:,None,None,:3]
   buckets[(bool(bush),int(j))].append((V.reshape(-1,3,3),np.tile(uv,(n,1,1)),np.tile(J,n)))
 pool=Pool('grove')
 for (bush,j),pieces in sorted(buckets.items()):
  T,U,J=(np.concatenate(q)for q in zip(*pieces))
  for ids in np.array_split(np.arange(len(T)),(len(T)+LIMIT-1)//LIMIT):
   pool.count+=1;name=f'grove_{pool.count:04d}'
   V=xyz(T[ids]);origin=(V.min(axis=(0,1))+V.max(axis=(0,1)))*.5
   N,A=raw_norm(T[ids]);N=np.repeat(N[:,None,:],3,axis=1)
   pool.send(name,V-origin,N,U[ids],J[ids])
   pool.instance(name,origin,fade=271 if bush else 0,src='shrub' if bush else 'canopy')
 library_pair(scene,pool)
 pool.done()
if __name__=='__main__':init();bake();build()

