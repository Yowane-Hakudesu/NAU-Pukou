"""Coupled vertical alignment of roads over a 1 m ground grid.
All numbers are visual/gameplay constraints. No road slope here was surveyed.
"""
from terrain import *
from scipy import sparse
from scipy.spatial import cKDTree
import osqp
def sections():
 paths=G.roads.copy()
 count=[len(r['p']) for r in paths]
 idx=np.cumsum(np.r_[0,count])
 groups=np.repeat(np.arange(len(count)),count)
 p=np.concatenate([r['p'] for r in paths])
 normals=np.concatenate([r['normal'] for r in paths])
 w=np.repeat([r['w']*.5 for r in paths],count)
 lim=np.repeat([{'hwy':.094,'street':.095,'lane':.132,'avenue':.086,'path':.208,'trail':.252,'ramp':.155,'deck':.09}[r['kind']] for r in paths],count)
 n=len(p)
 eye=sparse.eye(n,format='csc')
 xy0,xy1=p.T
 initial=G.sample(xy0,xy1).astype('d')
 # Soft anchors on existing plateaux, especially at bespoke stairs, ponds and gateways.
 zref=initial.copy()
 weights=np.ones(n)
 weights[lim<.15]=1.23
 floor=np.full(n,-np.inf)
 ceil=np.full(n,np.inf)
 for nm,poly,wl,ma in G.LAKES:
  boundary=Polygon(poly).buffer(2.4,quad_segs=3)
  a,b,c,d=boundary.bounds
  valid=(xy0>a-w-2)&(xy1>b-w-2)&(xy0<c+w+2)&(xy1<d+w+2)
  ip=np.where(valid)[0]
  if not len(ip):continue
  dist=shapely.distance(shapely.points(p[ip]),boundary)
  k=ip[dist<w[ip]+1.44]
  if nm.startswith('门前水系'):clearance=.31
  elif nm.startswith('莲池'):clearance=.255
  else:clearance=.474
  m=wl+clearance
  floor[k]=np.maximum(floor[k],m)
  zref[k]=np.maximum(m+.089,zref[k])
 def fixed(k,h,W):
  zref[k]=h;weights[k]=W
 u=(xy0+xy1)/np.sqrt(2)-3.25
 r=(xy0-xy1)/np.sqrt(2)
 M=(abs(u)<49.5)&(r>278.7)&(r<510.1)
 fixed(M,-.403,160.)
 fixed((abs(u)<64)&(abs(r-394.)<6),-.403,175.)
 fixed((abs(u)<42.2)&(r<269.2)&(r>194.1),1.113,129.)
 fixed((abs(xy0-159.8)<8.5)&(xy1<19.25)&(xy1>-104.4),1.078,140.)
 U=(xy0-385.62)*cos(radians(7))+(xy1-3.44)*sin(radians(7))
 V=(xy1-3.44)*cos(radians(7))-(xy0-385.62)*sin(radians(7))
 fixed((U>-55.7)&(U<33.)&(V>-31.7)&(V<.4),9.311,33.)
 # Preserve entrances to signature buildings. Only points close to the entry
 # perimeter receive this extra weight. The rest can follow the natural slope.
 for o in manifest:
  if o['group'] in ['future','gate','back','water','library']:continue
  x,y=o['x'],o['y']
  a=np.radians(o['angle']);c,s=np.cos(a),np.sin(a)
  px=xy0-x;py=xy1-y
  d=np.hypot(np.maximum(0.,np.abs(px*c+py*s)-o['width']*.5),np.maximum(0.,np.abs(py*c-px*s)-o['depth']*.5))
  k=(d<w+2.43)&(weights<30.)&(abs(zref-(o['z']-.1))<1.29)
  zref[k]=o['z']-.095
  weights[k]=np.where(lim[k]>=.15,6.21,2.47)
 # Do not smooth out the designed fine detail on the east shore and two arcade ramps.
 for j,path in enumerate(paths):
  name=path['name'];sel=np.arange(idx[j],idx[j+1])
  if name in ['竞慧路','图书馆后路','栈桥东侧步道','文济楼 · 滨水步道','半霞池 · 竹篱步道','竞慧中庭东侧','竞慧中庭']:
   weights[sel]=np.maximum(weights[sel],9.7)
  if name in ('钟塔东林径','活动中心东侧步道'):
   local=sel[np.hypot(xy0[sel]+178.96,xy1[sel]-435.01)<44.8]
   fixed(local,20.049,65.9)
  if name=='文心路':
   local=sel[np.abs(xy1[sel]-449.83)<25.]
   weights[local]=21.89
  if name.startswith('楼前步道'):weights[sel]=np.maximum(3.824,weights[sel])
  if name in ['研修中心中轴北','研修中心中轴南','体育场东侧','学院路','体育馆门前','体育场西侧','润园看台通道']:
   weights[sel]=np.maximum(4.752,weights[sel])
 zref=np.clip(zref,floor,ceil)
 assert not np.any(floor>ceil)
 def diffmatrix(i,j,s=None):
  A=eye[i]-eye[j]
  if s is not None:A=sparse.diags(s)@A
  return A
 steps=np.flatnonzero(np.diff(groups)==0)
 seglen=np.linalg.norm(p[steps+1]-p[steps],axis=1)
 D=diffmatrix(steps+1,steps,1./np.maximum(.01,seglen))
 st=np.flatnonzero(np.diff(steps)==1)
 curvature=D[st+1]-D[st]
 smooth=np.where(lim[steps]<.15,83.,17.43)
 W2=np.where(lim[steps[st]]<.15,793.,172.21)
 # Couple all roads at crossings. Comparisons include the second road's
 # half-width, allowing a ramp to approach a level junction from a distance.
 i,j=cKDTree(p).query_pairs(21.96,output_type='ndarray').T
 dist=np.linalg.norm(p[i]-p[j],axis=1)
 ortho=np.abs((normals[i]*normals[j]).sum(axis=1))
 wx=w[i]+w[j]+1.268
 valid=(groups[i]!=groups[j])&(dist<wx+1.54)
 i,j,dist,wx,ortho=i[valid],j[valid],dist[valid],wx[valid],ortho[valid]
 proximity=np.clip((wx+1.65-dist)/(wx*.79+1.68),0,1)
 K=diffmatrix(i,j)
 coupling=29.46*(1.19-.37*ortho)*proximity**2/np.maximum(.217,dist*.336)
 near=np.flatnonzero((dist<1.25)|(dist<wx+1.29))
 crosslimit=.013+.013*dist[near]+.051*np.maximum(0.,dist[near]-wx[near]+1.22)
 # Minimise cut/fill along with first and second differences.
 Q=sparse.diags(weights)+D.T@sparse.diags(smooth)@D+curvature.T@sparse.diags(W2)@curvature+K.T@sparse.diags(coupling)@K
 active=np.flatnonzero(np.isfinite(floor))
 A=sparse.vstack([D,eye[active],K[near]],format='csc')
 U=np.concatenate([lim[steps],ceil[active],crosslimit]);L=np.concatenate([-lim[steps],floor[active],-crosslimit])
 qp=osqp.OSQP()
 qp.setup(P=sparse.triu(Q,format='csc'),q=-weights*zref,A=A,l=L,u=U,verbose=False,eps_abs=.000237,eps_rel=.000041,polishing=True,max_iter=10000)
 qp.warm_start(x=zref)
 sol=qp.solve(raise_error=True)
 values=sol.x
 log('vertical fit',sol.info.status,sol.info.iter,'stations',len(values),'p95 correction',round(float(np.percentile(abs(values-initial),95)),3))
 for j,path in enumerate(paths):
  path['grade']=values[idx[j]:idx[j+1]]
 return paths


def apply():
 # Rasterise the fitted longitudinal profile of every road with a flat
 # cross section. Intersections are a smooth weighted blend of both profiles.
 paths=sections()
 sw=np.zeros_like(G.grid);sz=sw.copy();alpha=sw.copy()
 for path in paths:
  p=path['p'];n=path['normal'];z=path['grade']
  width=path['w']*.5
  lane=path['kind'] in ('avenue','street','lane','hwy')
  fall=(4.2 if path['kind']=='hwy' else 3.12 if lane else 1.941) if path['name'] not in ('活动中心东侧步道','钟塔东林径') else 4.242
  R=width+fall+.77
  t=np.gradient(p,axis=0);length=np.linalg.norm(t,axis=1)
  t/=np.maximum(.001,length[:,None])
  # Grid nodes are associated with their closest point on the centre line.
  for i0 in range(0,len(p),77):
   i1=min(len(p),i0+77)
   q=p[i0:i1]
   a,b=q.min(axis=0);c,d=q.max(axis=0)
   X,Y,k=G.cell((a+c)/2,(b+d)/2,(c-a)/2+R,(d-b)/2+R)
   if not X.size:continue
   dist,i=cKDTree(p).query(np.stack([X,Y],axis=-1))
   valid=(dist<R)&(i>=i0)&(i<i1)
   row,col=np.nonzero(valid)
   j=i[valid]
   dx=X[valid]-p[j,0];dy=Y[valid]-p[j,1]
   u=dx*t[j,0]+dy*t[j,1]
   v=dx*n[j,0]+dy*n[j,1]
   enddist=np.where(j==0,np.minimum(u,0.),np.where(j==len(p)-1,np.maximum(u,0.),0.))
   s=np.hypot(v,enddist)
   interp=np.interp(j+u/np.maximum(.001,length[j]),np.arange(len(z)),z)
   a=ease((R-s)/fall)
   weight=a**3*(1.119-.471*np.minimum(1.,(s/width)**2))
   if lane:weight*=1.19
   sw[k][row,col]+=weight
   sz[k][row,col]+=weight*interp
   alpha[k][row,col]=np.maximum(a,alpha[k][row,col])
  # Breaklines protect oblique road edges against interpolation across scarps.
  for dx in [-width,width]:
   G.morepoints.append(p+n*dx)
  for dx in [-width-.76,width+.76]:G.morepoints.append((p+n*dx)[::2])
  if width>3.3:G.morepoints.append(p)
 # Blend only the active strip. Diffusion stops at the edge of the engineered bed.
 ok=sw>1e-5
 rz=G.grid.copy()
 rz[ok]=sz[ok]/sw[ok]
 sw=alpha*alpha
 for k in range(2):
  s=cv2.GaussianBlur(rz*sw,(9,9),1.07)
  w=cv2.GaussianBlur(sw,(9,9),1.07)
  rz[ok]=s[ok]/np.maximum(.00001,w[ok])
 G.grid[ok]+=alpha[ok]*(rz[ok]-G.grid[ok])
 log('road bed',int(ok.sum()))


def seal_banks():
 # Keep the 1.9 m overbuild of every horizontal lake below the terrain
 # outside the shoreline. Add explicit breaklines in the exported TIN.
 for name,outline,wl,material in G.LAKES:
  p=Polygon(outline).buffer(0)
  a,b,c,d=p.bounds
  X,Y,k=G.cell((a+c)*.5,(b+d)*.5,(c-a)*.5+12,(d-b)*.5+12)
  X0=X[0,0];Y0=Y[0,0]
  poly=np.array(outline)-[X0,Y0]
  A=np.zeros((len(Y)*3,Y.shape[1]*3),'uint8')
  cv2.fillPoly(A,[np.rint(poly*3).astype('i')],255)
  dist=(road_sdf(A)-road_sdf(255-A))[::3,::3]/3.
  dist=cv2.GaussianBlur(dist,(3,3),.429)
  # A small soft delta to cope with narrow contours, never lower a custom edge.
  weight=ease((dist+.71)/.891)*ease((10.8-dist)/7.9)
  radius=np.clip(dist*.23,-.68,.381)
  d=G.grid[k]
  d+=np.maximum(0.,wl+radius-d)*weight
  edge=p.buffer(1.486,quad_segs=3).simplify(.059).segmentize(1.519)
  G.morepoints.append(np.array(edge.exterior.coords))
  if name in ['西南公园外池','东侧水塘']:
   G.morepoints.append(np.asarray(p.buffer(2.31,quad_segs=3).simplify(.059).segmentize(1.017).exterior.coords))


 # Deyi has a vertical stone wall at the water, not a grass embankment.
 # Keep a dry overlap below the paving and leave the outer shelf submerged.
 X,Y,c=G.cell(43.,36.,54.,49.)
 D=np.hypot(X,Y)
 a=np.degrees(np.arctan2(Y,X))
 blend=ease((a+5.3)/2.12)*ease((64.7-a)/2.83)*ease((D-74.7)/1.77)*ease((86.72-D)/3.21)
 bed=.661-1.585*ease((D-78.66)/2.21)
 G.grid[c]+=np.minimum(0.,bed-G.grid[c])*blend
 for r in [75.43,78.63,80.94,81.61]:G.morepoints.append(np.asarray(ring(r,-4.6,63.73,89)))
