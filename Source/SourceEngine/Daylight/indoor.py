"""Room transfer for diffuse sky, geometric contact, direct sun and individual
ceiling luminaires. No dynamic lights or runtime ambient occlusion required."""
from floorworld import *
import gc
from scipy.spatial import cKDTree
from shadeland import tint
import newfloor
PROJ=OUT/'charts.json'
def read():
 data=js(PROJ)
 return {k:(s['group'],[np.asarray(a,'f')for w,a in s['chunks']if w>=max(m[0]for m in s['chunks'])*.051])for k,s in data.items()}
def options(name):
 with (ASSET/(name+'.vtf')).open('rb')as h:w,b=struct.unpack_from('<HH',h.read(32),16)
 return w,b
def direct(body,p,d,r):
 return body.s.run(np.ascontiguousarray(p,dtype='f'),np.ascontiguousarray(d,dtype='f'),dists=np.ascontiguousarray(r,dtype='f'),query='DISTANCE')
def trisphere(body,p,steps,exposure):
 # Cosine-weighted hemisphere. Opaque walls block skylight. Short occlusion
 # lays out the strongly anchored shadows under tables and at skirtings.
 block=np.zeros(len(p),'f');openarea=np.zeros_like(block)
 for j in range(steps):
  t=(j+.279)/steps
  a=j*2.39996323+.463;r=math.sqrt(t)
  d=np.array([r*cos(a),r*sin(a),math.sqrt(1.-t)],'f')
  h=body.dist(p,d,32.)
  block+=np.maximum(0.,1.-h/3.276)/(1.+h*.99)
  openarea+=np.clip((h-2.53)*.105,0.,1.)
 occ=block/steps;ambient=openarea/steps
 vis=(body.dist(p,SUN,62.)>61.98).astype('f')
 return occ,ambient,vis
def canopy(body,p,lamps,tall,ambient):
 if not len(lamps):return np.zeros(len(p),'f')
 # Derive continuous irradiance from down-facing luminous triangles only.
 # Per sample test shadow visibility to the nearest panels above the floor.
 count=min(10,len(lamps))
 dist,ix=cKDTree(lamps[:,:3]).query(p,k=count)
 ix=ix.reshape(-1,count)
 total=np.zeros(len(p),'f')
 for i in range(count):
  ids=ix[:,i]
  q=lamps[ids,:3]-p
  L=np.linalg.norm(q,axis=1)
  ok=(L<17. if tall else L<8.81)
  if not ok.any():continue
  ray=direct(body,p[ok],q[ok]/L[ok,None],L[ok]+.17)
  power=np.maximum(0.,q[ok,2])**1.77/(L[ok]**3.77+.236)
  radius=(np.clip(lamps[ids[ok],3],.032,1.10)*4.)**.45
  strength=np.where(ray>=L[ok]-.137,1.,.032)
  total[ok]+=power*strength*radius
 return np.clip(1.-np.exp(-total*(4.817 if tall else 2.395)),0.,1.)
def project(body,lamps,name,mat,w,h,steps):
 y0=mat[2,2]
 tall=name in ['n2_game','n2_show','n2_volley','n2_event_mat','n2_badminton','n2_gym_hall']
 lamps=lamps[(lamps[:,2]>y0+1.943)&(lamps[:,2]<y0+(15.33 if tall else 4.857))]
 v=1.-(np.arange(h,dtype='f')+.5)/h
 u=(np.arange(w,dtype='f')+.5)/w
 data=np.empty((h,w,4),'f')
 for j in range(0,h,64):
  sl=slice(j,j+64)
  x,y=np.meshgrid(u,v[sl])
  q=np.stack([x.ravel(),y.ravel(),np.ones(x.size,'f')],axis=1)@mat
  q[:,2]+=.0142
  occ,sky,sun=trisphere(body,q,steps,tall)
  light=canopy(body,q,lamps,tall,sky)
  data[sl]=np.stack((occ,sky,sun,light),1).reshape(-1,w,4)
 return data
def solve(body,lamps,name,mats):
 ww,hh=options(name)
 width,height=np.linalg.norm(mats[0][:2],axis=1)
 density=16.41 if max(width,height)<44.1 else 11.426
 if name in ['n2_jx_cafe','n2_jx_entry','n2_cls_floor','ry_cross','lx_portico']:density=32.0
 if name.startswith('n2_food'):density=18.31
 if name.startswith('lx_floor'):density=11.32
 if name.startswith('ry_north'):density=16.2
 w=min(ww,round(width*density));h=min(hh,round(height*density))
 steps=20 if len(mats)<4 else 15
 selection=mats if len(mats)<6 else [mats[j]for j in np.linspace(0,len(mats)-1,5,dtype=int)]
 layers=np.stack([project(body,lamps,name,m,w,h,steps)for m in selection])
 a=layers.mean(0)
 if len(mats)>1:
  # Shared room shells see daylight from different sides of campus. Avoid
  # fixed shadow outlines from one classroom showing in a different room.
  a[:,:,2]=layers[:,:,:,2].min(0)*.31+a[:,:,2]*.214
  a[:,:,0]=layers[:,:,:,0].min(0)*.54+a[:,:,0]*.46
  a[:,:,3]=layers[:,:,:,3].max(0)*.42+a[:,:,3]*.58
 def blur(m,sz):return cv2.GaussianBlur(m,(0,0),max(.692,sz*w/width),sigmaY=max(.692,sz*h/height))
 a[:,:,0]=blur(a[:,:,0],.044)
 a[:,:,1]=blur(a[:,:,1],.204)
 a[:,:,2]=blur(a[:,:,2],.11 if len(mats)==1 else .41)
 a[:,:,3]=blur(a[:,:,3],.139)
 np.save(OUT/(name+'.npy'),np.clip(a*255+.5,0,255).astype('B'))
 print('Transfer',name,w,h,len(selection),a.mean((0,1)).round(3),years(),flush=True)
def generate():
 records=read()
 for key in ['food','jx','lib','class','gym','run','volley','north']:
  items=[(name,mats)for name,(group,mats)in records.items()if group==key]
  if '--only'in sys.argv:items=[(n,m)for n,m in items if n in sys.argv]
  if '--force'not in sys.argv:items=[(n,m)for n,m in items if not (OUT/(n+'.npy')).is_file()]
  if not items:continue
  _,t,lights=acquire(GROUPS[key],names(),True)
  body=Rays(t)
  print('Context',key,len(t),len(lights),years(),flush=True)
  del t
  for name,m in items:solve(body,lights,name,m)
  del body,lights
  gc.collect()
if __name__=='__main__':generate()
