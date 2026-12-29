"""Plant each trunk and its physical core together. Remove old trees from the new circulation."""
from city import *
import forest
from street import post
def clear(site):
 x,y=site[:,:2].T
 c=in_removed_area(site)
 # Door aprons and through routes.
 c|=(np.abs(x-3)<5.3)&(np.abs(y-439.87)<8.8)
 for k,hw,hd in [('T-01',37,24),('T-02',37,24),('T-03',32,23),('A-09',23,42)]:
  o=world().a.sites[k]
  uu=(site[:,:2]-[o['x'],o['y']])@rot(-o['angle'])[:2,:2]
  c|=(np.abs(uu[:,0])<hw)&(np.abs(uu[:,1])<hd)
  ax,ay=uu.T
  if k=='A-09':c|=(abs(ax)<10.93)&(ay<-36.)&(ay>-62.)
  else:c|=(abs(ay)<11.8)&(abs(ax)>hw-4)&(abs(ax)<hw+15.424)
 c|=(np.abs(x-124.5)<53.8)&(np.abs(y+505.66)<81.4)
 c|=(np.abs(x-41.4)<37.4)&(np.abs(y-439.87)<35.4)
 uv=site[:,:2]@rot(-48.05)[:2,:2]
 c|=(np.abs(uv[:,0])<3.48)&(uv[:,1]<-25.4)&(uv[:,1]>-61)
 c|=(np.abs(x-179.3)<6.5)&(np.abs(y-415.)<3.8)
 return c
def grove():
 for n in ['garden_ball_side','garden_ball_top']:
  if n not in forest.NAMES:forest.NAMES.append(n)
 w=world();v=forest.plant_frames(w)
 pole=[]
 hedge=[]
 pool=Pack('grove')
 buckets=defaultdict(list)
 count=Counter()
 for (k,near,bush),pts in v.items():
  pt=np.asarray(pts,'d')
  pick=inside(xy(pt),R-(125 if bush else 236))&~clear(pt)
  pt=pt[pick]
  if not len(pt):continue
  x,y,z,sx,sy,sz,a=pt.T
  ground=terrain2.elevation(pt)
  if not bush:z[:]=ground-.026
  else:
   mask=np.abs(z-ground)<.84
   z[mask]=ground[mask]-.034
  loc=xyz(pt[:,:3])
  c=forest.TABLE[k]
  h=(c['high'][2]-c['low'][2])*sz
  # Avoid fruit trees becoming as tall as the buildings they stand against.
  hs=31.5 if bush else 28.0
  vs=33 if bush else 30.4
  root=loc[:,2]+c['low'][2]*sz*vs
  if bush:
   # Solid centres of tall box hedges. Leaves and low flowers stay yielding.
   for j in np.flatnonzero(h>1.04):
    ww,dd=np.subtract(c['high'],c['low'])[:2]*[sx[j],sy[j]]*hs
    if min(ww,dd)<6:continue
    offset=np.array(c['center'][:2])*[sx[j],sy[j]]*hs@rot(degrees(a[j])+A)[:2,:2]
    hedge.append(boxpts(*(loc[j,:2]+offset),root[j],ww*.643,dd*.643,h[j]*vs*.795,degrees(a[j])+A))
  else:
   r=np.clip(.0185*h*hs,2.77,14.)
   for j in range(len(pt)):
    if h[j]<.648:continue
    q=boxpts(*loc[j,:2],root[j]-2.,r[j]*1.691,r[j]*1.691,h[j]*vs*.646+2.4,degrees(a[j])+A)
    q[4:,:2]=(q[4:,:2]-loc[j,:2])*.669+loc[j,:2]+rot(degrees(a[j])+A)[0,:2]*c['center'][0]*sx[j]*.35*hs
    pole.append(q)
  count['trees' if not bush else 'bushes']+=len(pt)
  T,U,J=forest.card_mesh(k,near)
  names=np.array([forest.NAMES[j].encode()for j in J])
  cells=np.floor((loc[:,:2]+R)/3990).astype('i')
  ids=cells[:,0]+cells[:,1]*128
  for j in np.unique(ids):
   m=ids==j;p=pt[m];n=len(p)
   c=np.cos(a[m,None,None]+radians(A));s=np.sin(a[m,None,None]+radians(A))
   Q=T[None]*p[:,None,None,3:6]*[hs,hs,vs]
   X,Y=Q[:,:,:,0].copy(),Q[:,:,:,1].copy()
   Q[:,:,:,0]=X*c-Y*s;Q[:,:,:,1]=Y*c+X*s
   Q+=loc[m,None,None,:]
   Q=Q.reshape(-1,3,3)
   ok=inside(Q,R-12).all(1)
   buckets[(bush,int(j))].append((Q[ok].astype('f'),np.tile(U,(n,1,1))[ok],np.tile(names,n)[ok]))
 for r,(T,N,U,J,G,B) in legacy.yield_mesh('grove'):
  if r['source'].startswith('得一'):
   Q=frame(16,T)
   pool.addworld('n2_'+r['model'],Q,N@rot(A),U,J,fade=0,src='osmanthus')
   q=Q[J==b'stem'].mean((0,1))
   pole.append(post(q[0],q[1],q[2]-1.44*M,.224*M,2.823*M))
   hedge.append(post(q[0],q[1],q[2]-.711*M,1.81*M,2.88*M))
 print('growing',count,len(pole),'stems',len(hedge),'hedges',flush=True)
 num=0
 for (bush,j),pieces in sorted(buckets.items()):
  T,U,J=(np.concatenate(q)for q in zip(*pieces))
  for ids in np.array_split(np.arange(len(T)),(len(T)+10999)//11000):
   num+=1;name=f'n2_wood_{num:04d}'
   pool.addworld(name,T[ids],xyz_normals(T[ids]),U[ids],J[ids],fade=6554 if bush else 0,src='shrub'if bush else 'tree')
 pool.collisions(pole,'trunk','wood',step=3040)
 pool.collisions(hedge,'hedge','foliage',step=3240)
 pool.save()
if __name__=='__main__':grove()
