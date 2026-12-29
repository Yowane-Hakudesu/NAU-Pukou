"""Harmonic coordinate field for the Hammer playable square.
All points authored in one ENU coordinate system. Landmark interiors and the
ceremonial axis are rigid. Spare distances are distributed through open land.
"""
import numpy as np
from pathlib import Path
from math import sin,cos,radians
import scipy.sparse as sp
import scipy.sparse.linalg as sl
CACHE=Path(__file__).resolve().parent/'cache'
N=4
EDGE=1088.
def table(S,M,ROT,OFFSET):
 file=CACHE/'coordinates.npz'
 if file.is_file() and file.stat().st_mtime>max(Path(__file__).stat().st_mtime,Path(__file__).with_name('cfg.py').stat().st_mtime):
  with np.load(file) as f:return f['x'],f['y']
 arr=np.arange(-EDGE,EDGE+1,N);n=len(arr)
 X,Y=np.meshgrid(arr,arr)
 R=X*ROT[0,0]+Y*ROT[1,0]+OFFSET[0];T=X*ROT[0,1]+Y*ROT[1,1]+OFFSET[1]
 fixed=(np.abs(R)>678)|(np.abs(T)>678)
 F=np.stack([X,Y],axis=-1)
 D=np.zeros_like(F)
 regions=np.zeros_like(X,'i'); groups=[]
 def pin(x,y,w,d,k,u,v,angle=0):
  xx=X-x;yy=Y-y;a=radians(angle)
  reg=(np.abs(xx*cos(a)+yy*sin(a))<=w)&(np.abs(yy*cos(a)-xx*sin(a))<=d)
  print('pin',x,y,k,reg.sum(),'overlap',(fixed&reg).sum(),flush=True)
  fixed[reg]=True;D[reg]=(F[reg]-np.array([x,y]))*(k/S-1)
  if len(groups) or k<M-1:groups.append((x,y));regions[reg]=len(groups)
 # Explicit translations are in the survey plane, prior to world rotation.
 pin(-8,15,64,69,M,0,0)
 pin(124,-498,53,85,32.,-9.,20.)
 pin(41.4,439.87,41,39,34.,0,15)
 pin(172.,-167.4,46,71,30.,25,-22,45)
 # Freeze the two fields and the frontages that share stairs with them.
 pin(180,335,65,94,25.1,14,16)
 pin(429.,148.,47,74,25.,1.,6.,4.8)
 # Uniform headings and door spacing in the main teaching blocks.
 pin(-108.,-107.,39.,27.,27.8,-34.,-29.)
 pin(-46.,-172.,40.,26.,27.8,-12.,-25.)
 pin(46.,-190.,31.,22.,27.6,22.,-24.)
 pin(89.,154.,80.,29.,25.8,21.,34.)
 pin(204.,6.,39.,75.,25.5,28.,0.)
 pin(582.,120.,25.,44.,27.,0.,0.,29)
 # Discrete p-harmonic extension. Large shears incur much more energy than
 # gentle contractions spread along a road or hillside.
 ids=np.arange(n*n).reshape(n,n);mov=~fixed.ravel()
 i=ids[1:-1,1:-1][~fixed[1:-1,1:-1]]
 m=len(i);I=np.zeros(n*n,'i');I[i]=np.arange(m)
 B=D.reshape(-1,2)
 allowed=[]
 for k in [1,n,n+1,n-1]:
  a=np.arange(n*n-k)
  a=a[(mov[a]|mov[a+k]|(regions.ravel()[a]!=regions.ravel()[a+k]))]
  allowed.append((a,a+k,.5 if k<=n else .25))
 a,b,c=(np.concatenate(v) for v in zip(*[(i,j,np.full(len(i),w))for i,j,w in allowed]))
 P=sp.coo_matrix((np.tile([1.,-1.],len(a)),(np.repeat(np.arange(len(a)),2),np.stack([a,b],1).ravel())),shape=(len(a),n*n)).tocsr()
 r=regions.ravel();j=np.flatnonzero(r>0)
 L=sp.coo_matrix((np.ones(len(i)+len(j)),(np.r_[i,j],np.r_[np.arange(len(i)),len(i)-1+r[j]])),shape=(len(r),len(i)+len(groups)))
 H=(P@L).tocsr();rhs=P@B;W=c
 # Sparse direct solve for both axes. Different weights give a mild infinity norm penalty.
 for step in range(7):
  E=H.T@sp.diags(W)
  z=sl.spsolve((E@H).tocsc(),-E@rhs,permc_spec='MMD_AT_PLUS_A')
  B[i]=z[:len(i)]
  g=(H@z+rhs)
  l2=(g*g).sum(1)/N**2*c*2
  new=c*(.022+l2)
  W=new if step==0 else W*.63+new*.37
  print('warp',step,'energy',round(np.sqrt(np.mean(l2)),4),'peak',round(np.sqrt(l2.max()),3),flush=True)
 for k,v in enumerate(groups):
  D[regions==k+1]+=z[len(i)+k]
  print('offset',v,z[len(i)+k].round(2),flush=True)
 from scipy.ndimage import gaussian_filter
 dx,dy=(gaussian_filter(v,2.25)for v in D.transpose(2,0,1))
 np.savez(file,x=dx,y=dy)
 return dx,dy
def sample(X,Y,Dx,Dy):
 a=np.clip((X+EDGE)/N,.001,Dx.shape[1]-1.001);b=np.clip((Y+EDGE)/N,.001,Dx.shape[0]-1.001)
 i=a.astype('i');j=b.astype('i');s=a-i;t=b-j
 def f(q):return (q[j,i]*(1.-s)+q[j,i+1]*s)*(1.-t)+(q[j+1,i]*(1.-s)+q[j+1,i+1]*s)*t
 return X+f(Dx),Y+f(Dy)
