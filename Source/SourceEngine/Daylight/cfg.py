"""Metric campus -> one continuous Hammer grid. Read-only dependency on the v1 authoring archives."""
from pathlib import Path
import os,sys,math,time,struct,json,shutil,subprocess
import numpy as np, cv2
from PIL import Image
from collections import Counter,defaultdict
HERE=Path(__file__).resolve().parent
WORK=Path(os.environ.get('NAU_WORK',HERE.parents[2]/'.work')).resolve()
DEV=WORK/'mapdev'
ROOT=Path(os.environ.get('NAU_ROOT',str(HERE.parents[2]))).resolve()
BASE=ROOT/'Source'/'SourceEngine'
INPUT=ROOT/'Source'
sys.path.extend([str(BASE),str(INPUT)])
ORIGINAL=DEV/'sandbox'/'nau_pukou'
PHOTOS=Path(os.environ.get('NAU_PHOTO', WORK/'reference'))
STAGE=HERE/'engine'
TMP=HERE/'cache'
ASSET=STAGE/'materials'/'nau'
MODEL=STAGE/'models'/'nau'
BUILDS=HERE/'models'
LOG=HERE/'logs'
SMD=HERE/'smd'
TEST=HERE/'trials'
for d in [ASSET,MODEL,TMP,BUILDS,LOG,SMD,TEST]:d.mkdir(exist_ok=True,parents=True)
os.environ.update(NAU_STAGING=str(STAGE),NAU_USE_SUN='1',NAU_TILES='48',NAU_WORK=str(WORK),NAU_BOUNCE='1',NAU_RAD_THREADS='5')
import build_config as bc
bc.LOG=LOG
bc.init()
from fast import writesmd
from nau_io import Archive
from mesh_data import World,raw_norm,KEYS
from valve_texture import vtf,vmt,rgb
from math import radians,cos,sin,pi,hypot,degrees
cv2.setNumThreads(2)
M=64./1.655
S=23.6
A=35.
R=16128
OFFSET=np.array([65.,-12.])
ROT=np.array([[cos(radians(A)),sin(radians(A))],[-sin(radians(A)),cos(radians(A))]])
OLD=np.array([112.,128.,0.])
def V(*args):return np.array(args,dtype='d')
def rot(a):
 c=cos(radians(a));s=sin(radians(a))
 return np.array([[c,s,0.],[-s,c,0.],[0.,0.,1.]])
import fieldmap
DST=fieldmap.table(S,M,ROT,OFFSET)
def distort(x,y):return fieldmap.sample(x,y,*DST)
def xy(p):
 p=np.asarray(p)
 x,y=distort(p[...,0],p[...,1])
 return (np.stack([x,y],-1)@ROT+OFFSET)*S
def xyz(v):
 v=np.asarray(v)
 out=np.empty(v.shape,'d');out[...,:2]=xy(v[...,:2]);out[...,2]=v[...,2]*M
 return out
def invxy(i,j,iters=23):
 r=i/S-OFFSET[0];q=j/S-OFFSET[1]
 a=r*ROT[0,0]+q*ROT[0,1];b=r*ROT[1,0]+q*ROT[1,1]
 x=a.copy();y=b.copy()
 for n in range(iters):
  xx,yy=distort(x,y)
  x=x+(a-xx)*.784
  y=y+(b-yy)*.784
 return x,y
def inside(v,r=R-4):return np.max(np.abs(np.asarray(v)[...,:2]),axis=-1)<r
def dist(p,q):
 return np.linalg.norm(xy(p)-xy(q))
def nominal(v,d=1.):
 a=np.array(v,dtype='d')
 J=np.stack([xy(a+np.array([1.,0.])*d/2)-xy(a-np.array([1.,0.])*d/2),xy(a+np.array([0.,1.])*d/2)-xy(a-np.array([0.,1.])*d/2)],axis=-2)/d
 return J
def writejs(f,q):Path(f).write_text(json.dumps(q,ensure_ascii=False,indent=1,default=lambda x:x.tolist()),'utf8')
def js(f):return json.loads(Path(f).read_bytes().decode('utf-8-sig'))
def years():return time.strftime('%H:%M:%S')
if __name__=='__main__':
 pts=np.stack(np.meshgrid(np.arange(-650.,735.,4.),np.arange(-690.,965.,4.)),-1)
 J=nominal(pts)
 r=np.linalg.svd(J,compute_uv=False)
 print('minimum determinant',np.linalg.det(J).min(),'minimum max scale',r.min(),r.max())
 q=xy(pts);a,b=invxy(q[...,0],q[...,1])
 print('roundtrip [metres]',np.max(np.abs(np.stack([a,b],-1)-pts)))
 ar=Archive()
 for t in ar.sites.values():
  if t['code'].startswith('P-'):continue
  pt=np.array([t['x'],t['y']])+np.array([t['width'],t['depth']])*np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])
  if np.max(np.abs(xy(pt)))>R-650: print(t['code'],xy(pt).round().astype(int).tolist())
 for v in [[-235,931],[-180,922],[390,-365],[0,0],[0,350],[125,-510],[540,400],[550,420],[685,161],[237,-627],[-320,-587],[0,77],[-67,73],[48,78],[44,-42]]:
  print(v,xy(v).round().astype(int),np.round(nominal(v)@ROT.T,2).ravel())
