"""Bake non-georeferenced height and walkability data for prototyping.
A 2048 m square around Deyi is sampled on an inclusive 0.50 m grid. Heights
reference the *built* TIN in geometry.nau, not the original grading controls.
Walkability is a single-valued preview for outdoor traversal, not a NavMesh.
"""
from nau_io import Archive,SRC,ROOT
from geom import rect
from exchange import tri_map
from pathlib import Path
from collections import Counter
import numpy as np
import cv2,math,json,csv,time
OUTPUT=ROOT/'Game'/'Navigation'
W=4097
SIDE=2048.
CELL=.5
X0,Y0=-1024.,1024.
N=W//2
from PIL import Image
H_UNIT=.001
H_ZERO=-16.
HMAX=H_ZERO+65535*H_UNIT
BAND={
 0:'未覆盖',1:'地面',2:'步道',3:'车行路',4:'场地',5:'铺地与台阶',6:'桥面与栈道',
 7:'水面',8:'建筑与固定构筑物',9:'车辆和街具',10:'树干',11:'坡度或高差过大'}
FLOORS={'Track','Pitch0','Pitch1','CourtBlue','CourtRed','CourtGreen','WetSlate','Road','RoadGrey','Paver','Concrete','Tarmac','Edge','StoneBorder','Granite','MusicStone','OldGranite','Deck','Grass','GrassDry','BrickGrey','BrickDark','InkMarble','Soil','MossPaver','Clover','Earth','Loam','Mosaic','Portal','Shore'}
WET={'Water','WaterStill','Pond'}
def to_grid(p):
 return (p[...,:2]-[X0,Y0])*[1/CELL,-1/CELL]
def from_grid(p):
 return p*[CELL,-CELL]+[X0,Y0]
def maskpoly(p):
 return np.rint(to_grid(np.array(p))*16).astype('i')
def fill(out,p,val):
 cv2.fillPoly(out,[maskpoly(p)],val,shift=4)
def pick(A,p):
 x,y=np.clip(np.rint(to_grid(np.array(p))).astype('i'),0,W-1).T
 return A[y,x]
def batches(n,maxn=450000):
 # Split vertically, so even one very large lake triangle fits the budget.
 r=np.cumsum(n,dtype=np.int64);offset=np.r_[0,r[:-1]];total=r[-1]
 for l in range(0,total,maxn):
  high=min(total,l+maxn)
  j0=np.searchsorted(r,l,side='right');j1=np.searchsorted(r,high-1,side='right')
  ix=np.arange(j0,j1+1,dtype='i')
  count=n[ix].copy();count[0]-=l-offset[j0];count[-1]-=r[j1]-high
  ids=np.repeat(ix,count)
  yield ids,(np.arange(l,high,dtype='int64')-offset[ids]).astype('i')
def raster(T):
 if not len(T):return
 q=to_grid(T)
 low=np.maximum(0,np.ceil(q.min(axis=1)-1e-6).astype('i'))
 hi=np.minimum(W-1,np.floor(q.max(axis=1)+1e-6).astype('i'))
 span=np.maximum(hi-low+1,0);area=span[:,0]*span[:,1]
 x,y=q[:,0].T
 a,b=(q[:,1]-q[:,0]).T
 c,d=(q[:,2]-q[:,0]).T
 z=T[:,0,2];g=T[:,1,2]-z;h=T[:,2,2]-z
 den=a*d-b*c;area[abs(den)<1.e-9]=0
 for t,i in batches(area):
  w=span[t,0]
  X=low[t,0]+i%w;Y=low[t,1]+i//w
  U=X-x[t];V=Y-y[t]
  dx=(U*d[t]-V*c[t])/den[t];dy=(V*a[t]-U*b[t])/den[t]
  ok=(dx>=-1e-6)&(dy>=-1e-6)&(dx+dy<=1.000001)
  v=z[t]+g[t]*dx+h[t]*dy
  yield (Y[ok]*W+X[ok]),v[ok],t[ok]
def heights(out,name):
 assert np.isfinite(out).all() and out.min()>=H_ZERO and out.max()<=HMAX,(out.min(),out.max())
 q=np.rint((out.astype('f8')-H_ZERO)/H_UNIT).astype('<u2')
 if name.endswith('.png'):Image.fromarray(q).save(OUTPUT/name,compress_level=4)
 else:q.tofile(OUTPUT/name)
 return dict(file=name,min_z_m=float(out.min()),max_z_m=float(out.max()))
def terrain():
 with np.load(SRC/'ground.npz')as raw:
  P=np.column_stack((raw['xy'],raw['z']));F=raw['f']
 G=np.full(W*W,-np.inf,'f')
 for tt in np.array_split(F,19):
  for index,z,_ in raster(P[tt]):
   G[index]=z
 G=G.reshape(W,W)
 assert np.isfinite(G).all(),int(np.sum(~np.isfinite(G)))
 return G
def allfloors(a):
 # Resolve floor heights from triangles, rejecting overhead objects and ledges
 # after rasterisation. Bridges can be several metres above the lake bed.
 from collections import defaultdict
 types=defaultdict(list)
 for o in a.objects:
  group=o['group'];root=group.split('/')[0];name=o['name'];code=o.get('code')
  if root in ('proto','plants','future','proxy','library')or name=='浦口校区 · 整地地表' or group.startswith('water/实拍推定'):continue
  numbered=name[:3].isdigit()
  if root=='back' and not(numbered or '城市水面'in group):continue
  if root=='street' and not group.endswith('步道细部'):continue
  # Filter before loading large archive members.
  isbuilding=root in ('food','class','admin','dorm','cultural')
  landmark=code in ('CUL-03','CUL-04','CUL-05') or '白帆'in name or '诚信亭'in name
  core=isbuilding and not landmark or root=='sport' and (code in ('S-12','S-13') or '看台'in name)
  walkset={'Paver','Concrete','Granite','MusicStone','StoneBorder','MossPaver'} if core else FLOORS
  mats=np.array([2 if m in WET else 1 if m in walkset else 0 for m in o['mats']])
  if not np.any(mats):continue
  P,L,I,mi,uv=a.mesh(o);T,J=tri_map(P,L,I);mat=mats[mi[J]]
  if not len(T):continue
  P=a.coords(o,P).astype('f8')
  V=P[I[T]];normal=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])
  up=(abs(normal[:,2])>.004)&(abs(normal[:,2])>np.linalg.norm(normal[:,:2],axis=1)*1.46)
  if np.any(mat==2):types[7].append(V[(mat==2)&up])
  keep=up&(mat==1)
  if not np.any(keep):continue
  if core:
   base=o['frame'][2]
   keep&=(np.max(V[:,:,2],axis=1)<base+1.45)
  if numbered:
   zone=3 if '车行路网'in group or root=='back' else 2
  elif '停车区'in group or '弧石'in name:zone=3
  elif '亲水木台 · 双向错缝' in name:zone=6
  elif code in ('W-01','W-02','W-03','W-04','W-05')or root=='water'and any(k in name for k in ('桥','平台','下沉','木台','观景')):zone=6
  elif root=='sport' and not core:zone=4
  elif core:zone=12
  elif '环路与入口'in name:zone=13
  else:zone=5
  if zone==6:
   # Omit chair seats, bridge parapets, rail caps, lamp bases.
   bridge={'Paver','Granite','Deck','Edge','MusicStone','StoneBorder','Concrete','Grass','Clover'}
   keep &= np.array([m in bridge for m in o['mats']])[mi[J]]
   if '栈道'in name:
    keep &= (np.array([m!='Edge' for m in o['mats']])[mi[J]]| (V[:,:,2].mean(1)>1.2))
   if '观景'in name:keep &= V[:,:,2].mean(1)<1.39
   if '桥'in name and not '湖桥'in name:
    keep &= np.array([m in ['Paver','Granite','Concrete'] for m in o['mats']])[mi[J]]
  if not np.any(keep):continue
  types[zone].append(V[keep].copy())
 # Sports courts are rendered as mesh instances.
 for k,g,points in a.scene['instances']:
  if k not in ('hoops','hoops_blue','tennis'):continue
  w,d,h=(16.99,33.96,.06) if k=='tennis'else (18.94,32.5,.066)
  for x,y,z,sx,sy,sz,yaw in points:
   v=np.c_[rect(x,y,w*sx,d*sy,math.degrees(yaw)),np.full(4,z+sz*h)]
   types[4].append(v[[[0,1,2],[0,2,3]]])
 return types
def ground_deck(a,G):
 batches_=allfloors(a)
 rasterbed=G.ravel();high=rasterbed.copy()
 mask=np.ones_like(rasterbed,dtype='B')
 wets=np.full_like(high,-1e4)
 for zone in [12,4,2,3,5,13,6,7]:
  if not batches_[zone]:continue
  batch=np.concatenate(batches_[zone])
  for T in np.array_split(batch,1+len(batch)//64000):
   for idx,z,t in raster(T):
    if zone==7:
     np.maximum.at(wets,idx,z);continue
    # Small terrain and model overlap is intended at stone nosings.
    max_dh={6:7.2,5:2.12,13:3.1,12:1.09,4:1.06}.get(zone,.85)
    good=(z>=high[idx]-.006)&(z-rasterbed[idx]<max_dh)
    ids=idx[good];np.maximum.at(high,ids,z[good])
    mask[ids]=5 if zone>11 else zone
 wet=wets>high+.026
 mask[wet]=7
 return high.reshape(G.shape),mask.reshape(G.shape)
def spawn_obstacles(a,high,M):
 # Blocking is intentionally conservative. It is independent of the UE-style
 # box proxies because a pier or staircase can also be traversed from above.
 for key,x,y,z,w,d,h,ang in a.scene['colliders']:
  if key in ('W-02','G-04') and h>1. and z>=1. and min(w,d)<.48:
   fill(M,rect(x,y,w+.456,d+.456,ang),8)
  if key.startswith('W-') or key=='G-04':continue
  if h<.7 and 'moat' not in key:continue
  if z>pick(high,[[x,y]])[0]+3.5:continue
  fill(M,rect(x,y,w+.5,d+.5,ang),8)
 for key,group,pts in a.scene['instances']:
  if group.startswith('back/') and key not in ('streetpole',):continue
  if key in ('tree_A','tree_B','palm','fan_palm','taxodium','garden','willow','orchardFruit','conifer')or key.startswith(('crown','wood','avenue')):
   for p in pts:
    x,y,z,sx,sy,sz,r=p
    if sz<2.55 and key!='orchardFruit':continue
    i=round(N+x/CELL);j=round(N-y/CELL)
    if 0<i<W and 0<j<W and M[j,i] not in (7,8):cv2.circle(M,(i,j),1,10,-1)
   continue
  shape=None
  if key.startswith('car'):shape=(4.47,1.82)
  elif key=='campusvan':shape=(5.12,1.98)
  elif key in ('streetpole','pathpole','lampBanner','bollard'):shape=(.31,.31)
  elif key=='bin':shape=(.72,.56)
  elif key=='bench':shape=(2.02,.53)
  elif key=='bike':shape=(1.69,.45)
  if shape:
   for x,y,z,sx,sy,sz,r,*rest in pts:
    fill(M,rect(x,y,shape[0]*sx+.35,shape[1]*sy+.35,math.degrees(r)),9)
 # Limit abrupt drops on terrain. Adjacent samples of stairways and paths are
 # governed by the per-step threshold in the game client.
 limit=.395
 steep=np.zeros_like(M,dtype=bool)
 for axis in range(2):
  gap=abs(np.diff(high,axis=axis))
  if axis:steep[:,1:]|=gap>limit;steep[:,:-1]|=gap>limit
  else:steep[1:]|=gap>limit;steep[:-1]|=gap>limit
 M[(M==1)&steep]=11
 M[:2,:]=M[-2:,:]=0;M[:,:2]=M[:,-2:]=0

def bake():
 timer=time.monotonic()
 OUTPUT.mkdir(parents=True,exist_ok=True)
 a=Archive();G=terrain()
 print('TIN',round(time.monotonic()-timer,2),G.shape,G.min(),G.max(),flush=True)
 H,M=ground_deck(a,G)
 print('Decks',round(time.monotonic()-timer,2),np.bincount(M.ravel()),flush=True)
 spawn_obstacles(a,H,M)
 cb=heights(G,'Ground.r16');cm=heights(H,'WalkHeight.png')
 Image.fromarray(M).save(OUTPUT/'Surface.png')
 outline=a.read('perimeter.json')
 toc=dict(version=1,area='NAU · local ENU, no survey or official geographic coordinates',dimension_px=[W,W],spacing_m=CELL,upper_left_enu=[X0,Y0],formula='x = -1024 + 0.5 * col, y = 1024 - 0.5 * row, z = -16 + value * 0.001',zero_m=H_ZERO,scale_m=H_UNIT,raw='unsigned 16-bit little endian, row-major, no header',terrain=cb,walk=cm,mask='Surface.png',values=BAND,possible_floor=[1,2,3,4,5,6],max_step_m=.412,cells_by_value={k:int(n)for k,n in enumerate(np.bincount(M.ravel()))},boundary_approx=outline,limitations='Height samples for preview only. Raster cannot encode underpasses, overhead obstructions or interiors. Obstacle categories include representative proxies. Rebuild engine navigation and collision after changes.')
 (OUTPUT/'grid.json').write_text(json.dumps(toc,indent=1,ensure_ascii=False),encoding='utf8')
 print('Output',round(time.monotonic()-timer,2),np.bincount(M.ravel()),cm,flush=True)
 a.file.close()
if __name__=='__main__':bake()
