"""Conceal Source's viewport cuts at two outer ponds with raised, planted banks.
Outside the campus, below the skyline. Original Blender lake boundaries stay intact.
"""
from model_materials import *
from gardens import cards,move,SURFACE
from forest import card_mesh

def strip(pool,scene,west=False):
 rng=np.random.default_rng(818+int(west))
 start,stop,z=(-94.,-38.,-2.2) if west else (-546.,-383.,7.15)
 n=int((stop-start)*2.1)
 def point(x,d,k):
  a,b=(-774.98+d,x) if west else (x,-758.92+d)
  return np.stack(np.broadcast_arrays(a,b,z+k),axis=-1)
 def line(x):return 3.44+1.22*np.sin(.0842*x)+.44*np.cos(.271*x)+.198*np.sin(.871*x)
 def rise(x):return 1.43+.386*np.sin(x*.314)+.383*np.cos(.1058*x)+.155*np.sin(.882*x)
 length=np.linspace(start,stop,n)
 top=line(length)
 banks=[]
 jitter=rng.uniform(-.037,.037,n)
 for d,k in [(.02,-1.77),(.022,.78),(.36,1.),(.66,.869),(.82,.598),(.935,.24),(1.,.063),(1.18,-.238),(1.29,-1.11)]:
  banks.append(point(length,top*d,rise(length)*k+jitter))
 grid=np.array(banks,'f').reshape(-1,3)
 base=np.arange(n*(len(banks)-1)).reshape(-1,n)[:,:-1].ravel()
 ix=(base[:,None]+np.array([0,1,1+n,0,n+1,n])).reshape(-1,3)
 T=grid[ix]
 uv=np.stack([T[:,:,int(west)]*.235,T[:,:,1-int(west)]*.217+T[:,:,2]*.299],axis=2)
 soil=((T[:,:,2].mean(1)-z)<.22)
 mtls=np.where(soil,NAMES.index('stone_rough'),NAMES.index('lawn'))
 pieces=[(T,uv,mtls)]
 if SURFACE not in NAMES:NAMES.append(SURFACE)
 for key,count in [('reed',2.9),('rush',3.2),('shrubB',.71),('wood4',.174),('willow',.063),('crown0',.16)]:
  num=round(count*(stop-start))
  x=rng.uniform(start+1,stop-1,num)
  if key in ['reed','rush']:
   t=rng.uniform(.88,1.09,num)
   d=line(x)*t
   h=(1.-t)*rise(x)*2.59-.013
   scale=rng.uniform(.76,1.89,num)
   t,u,m=cards(scene,key)
  elif key=='shrubB':
   d=line(x)*rng.uniform(.51,.787,num)
   h=rise(x)*.663
   scale=rng.uniform(.79,1.462,num)
   t,u,m=card_mesh(key)
  else:
   d=line(x)*rng.uniform(.247,.578,num)
   h=rise(x)*.771
   scale=rng.uniform(6.6,12.,num)
   t,u,m=card_mesh(key)
  rot=rng.uniform(0,math.tau,num)
  p=np.c_[point(x,d,h),scale,scale,scale,rot]
  v=move(p,t)
  # Keep geometry inside the compile cube, avoid a hard clip in the crown.
  axis=1-int(west);lo=-759.55 if not west else -775.55
  v[:,:,axis]=np.where(v[:,:,axis]<lo,lo+.27*(lo-v[:,:,axis]),v[:,:,axis])
  pieces.append((v,np.tile(u,(num,1,1)),np.tile(m,num)))
 T,U,J=[np.concatenate(a)for a in zip(*pieces)]
 N,A=raw_norm(T)
 assert np.max(np.abs(xyz(T)[:,:,:2]))<R
 for j,ids in enumerate(np.array_split(np.arange(len(T)),math.ceil(len(T)/11800))):
  v=xyz(T[ids])
  a=(v.min((0,1))+v.max((0,1)))*.5
  name='edgewood_%d_%d'%(int(west),j)
  pool.send(name,v-a,np.repeat(N[ids,None,:],3,axis=1),U[ids],J[ids])
  pool.instance(name,a,src='西侧 · 芦苇及林地' if west else '南侧 · 芦苇及林地')
 print('Fringe',west,len(T),flush=True)

