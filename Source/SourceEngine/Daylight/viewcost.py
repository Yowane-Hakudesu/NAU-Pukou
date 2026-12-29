"""Estimate the upper bound of triangles selected by each fixed camera.
Used only to choose where to spend the GPU budget (no command-line hacks)."""
from campusmap import *
from phys_qc import spmatrix
import re,detaillevels
def models(use_lod=False):
 ps=list(resources())
 mst={m['name']:m for p in ps for m in p['models']}
 info={}
 for k,r in mst.items():
  if k.startswith('h2_'):
   continue
  h=(MODEL/(k+'.mdl')).read_bytes()
  mn,mx=np.frombuffer(h,'<f4',6,128).reshape(2,3)
  origin=(mn+mx)*.5;radius=np.linalg.norm(mx-mn)*.5
  freq=r['faces'];switch=[]
  if use_lod:
   for metric,_ in detaillevels.rules(k,freq):
    f=SMD/(k+'_lod'+str(metric)+'.smd')
    if f.exists():
     rows=f.read_bytes().partition(b'\ntriangles\n')[2]
     switch.append((metric,len(rows.splitlines())//4))
  info[k]=[origin,radius,freq,switch]
 result=[]
 for p in ps:
  for v in p['instances']:
   k=v['model']
   if k not in info:continue
   origin,radius,freq,sw=info[k];sky=p['name']=='sky'
   center=origin@spmatrix(v)+v['origin']
   result.append((k,center,radius,freq,sw,v['fade'],sky))
 return result
def count(data,camera):
 name,pos,pitch,yaw,dur,walk=camera
 p=np.array(pos)
 xx=np.radians(yaw);yy=np.radians(pitch)
 x=V(cos(xx),sin(xx),0)
 z=V(0,0,1)
 mat=np.stack([-x*sin(yy)-z*cos(yy),V(-sin(xx),cos(xx),0),x*cos(yy)-z*sin(yy)])
 loc=np.array([q[1] for q in data])
 d=loc-p
 r=np.array([q[2] for q in data])
 dist=np.linalg.norm(d,axis=1)
 fade=np.array([q[5] for q in data])
 sky=np.array([q[6] for q in data])
 y,x,z=(d@mat.T).T
 visible=(((dist<fade)|(fade<.1)) & (abs(x)<z*1.333+1.667*r)&(abs(y)<z*.75+1.25*r)&(z+r>0)) |sky
 total=Counter()
 for j in np.flatnonzero(visible):
  k,pt,radius,freq,sw,fade,is_sky=data[j]
  for metric,count in sw:
   if dist[j]*100/741.7>metric:freq=count
  tag=re.sub('_[0-9]+$','',k)
  if tag.startswith('lx_furn'):tag='books'
  if tag.startswith('n2_prop_'):tag='props'
  if tag.startswith('gym_'):tag='gym'
  total[tag]+=freq
 return visible.sum(),sum(total.values())/1e6,[(k,int(v/1000)) for k,v in total.most_common(5)]
if __name__=='__main__':
 v=js(HERE/'perf1.json')['views']
 a=models(False);b=models(True)
 for cam in v:
  n,tris0,f=count(a,cam)
  _,tris,l=count(b,cam)
  print(cam[0],n,round(tris0,3),round(tris,3),' '.join(k+'='+str(v)for k,v in l))
