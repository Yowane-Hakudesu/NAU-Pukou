"""Diffuse radiance probes for the walkable exhibits, in the same frame as the .glb.
Two independent fields: daylight through openings, and local lamps. The sun,
near emitter shadows and glass are still evaluated dynamically by the renderer.
Uses cosine paths, visibility-tested light samples, diffuse colour transfer,
and first-order directional moments on a stagger-free metre grid.
"""
from campus_io import *
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
import time
STEP={'Deyi':.825,'Arena':.628,'Ceremony':.628,'Classroom':.184,'QinS':.116,'QinN1':.116,'QinN2':.116,'Qin10':.116,'Qin13':.116}
OPEN=set(PANES)|{'ArenaWin'}
def rowdot(a,b):return np.einsum('ij,ij->i',a,b)
def unit(a):return a/np.maximum(np.sqrt(rowdot(a,a)),1.e-12)[:,None]
def frame(v):
 u=np.roll(v,1,axis=1)*np.float32([1.,-1.,1.])
 v0=unit(np.cross(u,v))
 return v0,np.cross(v0,v)
def hemis(rng,n):
 p=unit(rng.standard_normal(n.shape,dtype='f'))
 return np.ascontiguousarray(unit(n+p))
def source(a):
 # Full furniture is visible to occupancy rays. Identical instanced books,
 # seats and stair treads remain positioned, material IDs are kept per face.
 p=[];c=[];total=0
 for i,m in enumerate(a.meshes):
  T=a.poses(i)
  for k,x,n,u,f,_ in a.parts(i):
   if k in OPEN:continue
   if len(f)>300 and len(T)>200 and a.name=='Deyi' and k.startswith(('Book','Page','Spine')):continue
   for j in range(0,len(T),64):
    q=T[j:j+64]
    w=x[None]@q[:,:,:3].transpose(0,2,1)+q[:,None,:,3]
    tri=w[:,f,:].reshape(-1,3,3)
    if len(tri)>3500 and a.name=='Deyi':
     size=np.ptp(tri,axis=1).max(1)
     tri=tri[size>.083]
    if not len(tri):continue
    p.append(np.asarray(tri,'f'))
    c.append(np.full(len(tri),KEYS.index(k),dtype='u2'))
    total+=len(tri)
 sc=rtcore_scene.EmbreeScene();verts=np.ascontiguousarray(np.concatenate(p),'f');del p
 g=TriangleMesh(sc,verts)
 d=np.array([[0,1.,0]],'f')
 sc.run(d,d,query='DISTANCE')
 ref=(np.asarray([list(bytes.fromhex(COLORS[k]))for k in KEYS],'f')/255.)**2.2
 ref=np.clip(ref,.024,.824)
 print('  scene',a.name,total,'triangles',flush=True)
 return sc,(g,verts),np.concatenate(c),ref
def luminaires(k,doc):
 group='arena'if k in ('Arena','Ceremony')else 'classroom'if k=='Classroom'else 'study' if k=='Deyi'else'qinroom'
 items=[]
 for l in json.loads((OUT/'lights.json').read_bytes())[group]:
  if k=='Arena' and '典礼' in l['name']:continue
  p=l['p']
  pos=np.float32([p[0]-doc.get('origin',0.),p[2],-p[1]])
  if group=='qinroom'and abs(pos[0])>5.99:continue
  dir=l['direction'] or [0.,0.,-1.]
  d=np.float32([dir[0],dir[2],-dir[1]])
  d=d/np.linalg.norm(d)
  size=min(l['size'],8.5)
  window=('漫射'in l['name']and group=='arena')or '窗'in l['name']or '阳台'in l['name']
  energy=l['power']*dict(arena=.192,study=.049,sign=.06,classroom=.062,qinroom=.107)[group]
  rad=31.7 if group=='arena'else float(np.clip(math.sqrt(l['power'])*.68+size*.4+2.68,4.,8.4))
  pos+=d*min(.33,.094+size*.033)
  items.append([*pos,*d,*np.float32(l['color'])*energy/math.pi,size,rad,window])
 a=np.array(items,'f')
 e,f=frame(a[:,3:6])
 return a,e*a[:,9,None],f*a[:,9,None]
def grid(k,box,scale):
 low=np.float32(box[0]);high=np.float32(box[1])
 low[1]-=.301;high[1]+=.13
 if k in ['Qin13','QinS']:high[2]+=1.35
 if k=='Qin10': low[2]-=1.22
 if k in ['QinN1','QinN2']: low[2]-=.54
 size=np.ceil((high-low)/scale).astype('i')+1
 step=(high-low)/(size-1)
 return low,step.astype('f'),size
def positions(index,size,low,step):
 return np.column_stack([index%size[0],(index//size[0])%size[1],index//(size[0]*size[1])]).astype('f')*step+low
def nearest(point,lo,step,size):
 b=np.clip(np.rint((point-lo)/step).astype('i'),0,size-1)
 return b[:,0]+size[0]*(b[:,1]+size[1]*b[:,2])
def lights_index(src,p):
 # A discrete distribution for a single next-event estimate per bounce.
 # Select nearby fixtures first. Visibility for the hypothesized sample is
 # always tested against the original scene (including the distant wall).
 tree=cKDTree(src[:,:3])
 rows=min(12,len(src))
 dists,which=tree.query(p,k=rows,workers=2)
 which=which.reshape(len(p),-1).astype('i')
 q=src[which]
 delta=p[:,None]-q[:,:,:3]
 sq=np.sum(delta*delta,axis=2)
 facing=np.sum(delta*q[:,:,3:6],axis=2)/np.sqrt(.16+sq)
 power=q[:,:,6:9].sum(axis=2)
 w=power*(.075+np.maximum(0.,facing))/(sq+.23+q[:,:,9]**2*.079)
 w=(w/w.sum(axis=1,keepdims=True))*.95+.05/rows
 return which,w,np.cumsum(w,axis=1)
def incident(scene,rng,p,n,field,T):
 ids,prob,cdf,loc,low,step,size=field
 a,u,v=loc
 cells=nearest(p,low,step,size)
 sel=np.sum(cdf[cells]<rng.random((len(cells),1),dtype='f'),axis=1).clip(0,len(ids[0])-1)
 j=ids[cells,sel]
 light=a[j]
 dest=light[:,:3]+u[j]*(rng.random((len(p),1),dtype='f')-.5)+v[j]*(rng.random((len(p),1),dtype='f')-.5)
 vec=dest-p
 r=np.maximum(.12,np.sqrt(rowdot(vec,vec)))
 vec/=r[:,None]
 pbr=np.maximum(0.,rowdot(n,vec))
 cone=np.maximum(0.,(np.clip(-rowdot(light[:,3:6],vec),.0,1.)-.29)/.71)
 taper=np.clip(1.-(r/light[:,10])**4,0.,1.)**2
 gain=cone**.767*pbr*taper/((.143+r**1.73)*prob[cells,sel])
 alive=gain>.0001
 if alive.any():
  d=scene.run(np.ascontiguousarray(p[alive]),np.ascontiguousarray(vec[alive]),query='DISTANCE')
  gain[alive]*=d>(r[alive]-.025)
 return T*light[:,6:9]*gain[:,None],light[:,11]>.5

def probe(scene,alb,materials,field,p,rays,rng,depth):
 # Use a rotated spherical Fibonacci pattern for each independent probe.
 i=(np.arange(rays,dtype='f')+.5)[None,:]
 phase=rng.random((len(p),1),dtype='f')
 v=(i+rng.random((len(p),1),dtype='f')-.5)*(2./rays)-1.
 period=(i*.61803398875+phase)*(2.*math.pi)
 lat=np.sqrt(np.maximum(.0,1.-v*v))
 d0=np.stack([np.cos(period)*lat,v,np.sin(period)*lat],axis=2).reshape(-1,3).astype('f')
 m=len(d0)
 lamp=np.zeros((m,3),'f');day=np.zeros_like(lamp)
 active=np.arange(m,dtype='i')
 origin=np.repeat(p,rays,axis=0)
 direction=d0
 path=np.ones_like(d0)
 for step in range(depth+1):
  q=scene.run(origin,direction,query='INTERSECT',output=1)
  far=(q['primID']<0)|(q['tfar']>128.)
  if far.any():
   dy=direction[far,1]
   light=np.maximum(.107,.46+.43*dy+.33*np.sqrt(np.maximum(.0,dy)))
   tint=np.where((dy<-.08)[:,None],np.float32([.47,.51,.42]),np.float32([.688,.79,1.]))
   day[active[far]]+=path[far]*tint*light[:,None]
  hit=~far
  if step==depth or not hit.any():break
  d=direction[hit]
  n=unit(q['Ng'][hit])
  n[rowdot(n,d)>0.]*=-1.
  origin=origin[hit]+d*q['tfar'][hit,None]+n*.0045
  path=path[hit]*alb[materials[q['primID'][hit]]]
  active=active[hit]
  rad,sky=incident(scene,rng,origin,n,field,path)
  day[active[sky]]+=rad[sky]
  lamp[active[~sky]]+=rad[~sky]
  direction=hemis(rng,n)
  if step>=1:
   ok=path.max(axis=1)>.018
   origin,direction,active,path=origin[ok],direction[ok],active[ok],path[ok]
   if len(active)==0:break
 def to_moment(a):
  np.clip(a,0.,1.675,out=a)
  avg=a.reshape(-1,rays,3).mean(axis=1)
  moment=(a.mean(axis=1,keepdims=True)*d0).reshape(-1,rays,3).mean(axis=1)
  return np.column_stack((avg,moment))
 return np.column_stack([to_moment(day),to_moment(lamp)])
def bake(k,rays=84,step=None,depth=2):
 t=time.time()
 print('GI',k,rays,depth,flush=True)
 doc=json.loads((OUT/'interiors.json').read_bytes())[k]
 low,dx,size=grid(k,doc['limits'],step or STEP[k])
 count=int(np.prod(size));print('  volume',size,count,flush=True)
 p=positions(np.arange(count),size,low,dx)
 loc=luminaires(k,doc)
 lut=[lights_index(loc[0],chunk)for chunk in np.array_split(p,1+count//85000)]
 field=(*[np.concatenate(v)for v in zip(*lut)],loc,low,dx,size)
 del lut
 scene,hold,materials,alb=source(Glb(k))
 rng=np.random.default_rng(73799)
 result=np.empty((count,12),'f')
 tick=time.time();block=127000//rays
 for j in range(0,count,block):
  result[j:j+block]=probe(scene,alb,materials,field,p[j:j+block],rays,rng,depth)
  if time.time()-tick>25:
   print('  %6.2f'%(j*100/count),'%',round(time.time()-t,2),'s',flush=True);tick=time.time()
 del scene,hold,materials,field
 gc.collect()
 print('  Day, lamps, avg irradiance',np.round(np.percentile(result[:,[1,7]],[10,35,50,80,90,99],axis=0).T,4).tolist(),flush=True)
 # Low-pass the four linear coefficients. Direction is normalized *after*
 # integration. RGB half for energy, UNORM8 for the two bent directions.
 vol=result.reshape((*size[::-1],12))
 path=OUT/(k+'.gi')
 with path.open('wb')as f:
  f.write(struct.pack('<4sIII6fII',b'IRR1',*size,*low,*dx,rays,depth))
  for j in [0,6]:
   for l in range(j,j+6):
    v=vol[:,:,:,l]
    v[:]=gaussian_filter(v,sigma=.634,mode='nearest')
   avg=vol[:,:,:,j:j+3]
   moment=vol[:,:,:,j+3:j+6]/np.maximum(.004,avg.mean(axis=3,keepdims=True))
   f.write(avg.astype('<f2').tobytes())
   f.write(np.clip(moment*127.+128.,0.,255.).astype('B').tobytes())
 print('  wrote',path.name,round(path.stat().st_size/2**20,2),'MiB',round(time.time()-t,2),'s',flush=True)
if __name__=='__main__':
 for k in (sys.argv[1:] or STEP):
  bake(k,int(os.environ.get('NAU_PROBE_SAMPLES','72'if k=='Deyi'else'88'if k in ('Arena','Ceremony')else'128')),depth=int(os.environ.get('NAU_BOUNCE_COUNT','2')))
  gc.collect()

