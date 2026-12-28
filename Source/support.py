"""Inspect root contact against model geometry at the placement origin.
This avoids reporting every lily pad, raised flower bed, bridge or curb as
an error relative to the terrain below. All values are in metres.
"""
from nau_io import *
from exchange import tri_map
import shapely as sh
from collections import Counter,defaultdict
import csv
def groundhits(A,xy):
 H=Height();ht=H(xy)
 del H
 candidates=[(np.arange(len(xy)),ht,np.full(len(ht),-1,dtype='i'))]
 tree=sh.STRtree(sh.points(xy))
 for i,h in enumerate(A.objects):
  name=h['name']
  if h['group'].split('/')[0] in ('future','proto','proxy','plants') or name.startswith('浦口校区 · 整地') or h['group'].startswith('water/实拍推定'):continue
  if h['group'].startswith('back') and not name[:3].isdigit():continue
  V,N,I,M,U=A.mesh(h)
  xyz=A.coords(h,V).astype('d')
  if not len(tree.query(sh.box(*xyz[:,:2].min(0),*xyz[:,:2].max(0)))):continue
  t,ix=tri_map(V,N,I)
  T=xyz[I[t]]
  if not len(T):continue
  C=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);T=T[abs(C[:,2])>.000005]
  a,b=tree.query(sh.box(*T[:,:,:2].min(1).T,*T[:,:,:2].max(1).T))
  if not len(b):continue
  Q=T[a]
  x,y,z=Q[:,0].T
  j,k,u=(Q[:,1]-Q[:,0]).T
  l,m,v=(Q[:,2]-Q[:,0]).T
  U,V=xy[b].T
  den=j*m-k*l
  X=((U-x)*m-(V-y)*l)/den
  Y=((V-y)*j-(U-x)*k)/den
  sel=(X>=-1.e-6)&(Y>=-1.e-6)&(X+Y<=1.000001)
  ids=b[sel];zs=z[sel]+X[sel]*u[sel]+Y[sel]*v[sel]
  if len(ids):candidates.append((ids,zs,np.full(len(ids),i,dtype='i')))
 return tuple(np.concatenate(kk) for kk in zip(*candidates))
def report(A):
 offsets={}
 for h in A.objects:
  if h['group']=='proto':
   v,*_=A.mesh(h)
   offsets[h['name']]=float(v[:,2].min())
 rows=[]
 for k,g,V in A.scene['instances']:
  if g.startswith('back') or not V:continue
  for i,p in enumerate(V):
   if k.startswith('lotus'):continue
   rows.append((k,g,i,*p[:3],p[5],p[2]+offsets.get(k,0.)*p[5]))
 values=np.array([r[3:]for r in rows]);xyz=values[:,:3];base=values[:,-1]
 ids,zh,labels=groundhits(A,xyz[:,:2])
 ref=xyz[ids,2]
 diff=ref-zh
 keep=np.isfinite(zh)
 nearest=np.full(len(rows),np.inf)
 # Signed difference from the nominal origin to the closest support.
 np.minimum.at(nearest,ids[keep],np.abs(diff[keep]))
 used=keep&(np.abs(diff)<=nearest[ids]+1.e-4)
 obj=np.full(len(rows),-1,dtype='i');obj[ids[used]]=labels[used]
 z=np.zeros(len(rows));z[ids[used]]=zh[used]
 # Pick the highest face touching or lying just below the prototype, allowing
 # for small intentional embeds such as lamp sleeves and cut trunks.
 can=keep&(zh<ref+.1)
 under=np.full(len(rows),-1e4)
 np.maximum.at(under,ids[can],zh[can]);gap=base-under
 counts=Counter();bins=defaultdict(list);suspect=[]
 for idx,r in enumerate(rows):
  k,g,i,x,y,n,sz,low=r
  if k in ('rail','life','lampBanner') or g.startswith('sport/'):continue
  if gap[idx]<.047 or under[idx]<-999 or low<z[idx]+.046:continue
  if k.startswith(('flower','salvia')) and gap[idx]<.225:continue
  loc=A.objects[obj[idx]]['name'] if obj[idx]>=0 else 'Ground'
  counts[k+' '+g]+=1;bins[k+' '+g].append(gap[idx])
  suspect.append([k,g,i,x,y,n,low,z[idx],under[idx],gap[idx],loc])
 print('Prototypes',len(rows),'Candidates',len(suspect))
 for k,count in counts.most_common(24):print(k,count,round(np.median(bins[k]),3),round(max(bins[k]),3))
 return suspect
if __name__=='__main__':
 a=Archive()
 rows=report(a)
 with open('support_objects.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['asset','layer','id','x','y','z','meshMin','closest','supportBelow','gap','name']);w.writerows(rows)
 a.file.close()
