"""Indoor daylight transfer, derived from the exact instances in the gaming BSP.
A floor may be split between several spatial chunks and can have repeated room
layouts. Recover its affine chart from the compiled triangle inputs first."""
from rayworld2 import *
import kit,model_materials as mt
import scipy.spatial
OUT=TMP/'rooms'
OUT.mkdir(exist_ok=True)
GROUPS={'lib':['library','deyi'],'jx':['jingxiu'],'class':['academy'],'gym':['gym','gymwing'],'food':['food'],'run':['runyuan'],'north':['north'],'volley':['volley']}
def decode(name):
 t,n,uv,m=parse(name)
 area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*(.5/M**2)
 slots=np.clip(((1-uv[:,0,1])*mt.SLOTS).astype('i'),0,len(KEYS)-1)
 lit=(m==b'ramp')&np.isin(slots,[kit.MATS[k]for k in kit.EMISSIVE if k in kit.MATS])
 relevant,labels=np.unique(m,return_inverse=True)
 solid=np.array([not k.startswith(OMIT)and k not in LEAVES for k in relevant])[labels.ravel()]
 ix=solid&(area>.000047)
 lamps=lit&(area>.014)&(area<4.72)&(n[:,0,2]<-.8)
 return t,n,uv,m,area,ix,lamps
def acquire(packs,requested,arrays=False):
 objs=defaultdict(list)
 for pack in campusmap.resources():
  if pack['name'] in packs:
   for o in pack['instances']:
    if not o['model'].startswith('h2_'):objs[o['model']].append(o)
 mats=defaultdict(list);tri=[];sources=[]
 def push(n,o,u,v):
  q=u@spmatrix(o).astype('f')/M+np.asarray(o['origin'],'f')/M
  a=np.linalg.lstsq(np.c_[v.reshape(-1,2),np.ones(v.shape[0]*3)],q.reshape(-1,3),rcond=None)[0]
  if not np.isfinite(a).all() or min(np.linalg.norm(a[:2],axis=1))<.43:return
  area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1).sum()*.5
  records=mats[n]
  for r in records:
   if np.max(np.abs(r[1]-a))<.041:
    r[1]=(r[1]*r[0]+a*area)/(r[0]+area)
    r[0]+=area;return
  records.append([area,a])
 for name,entries in objs.items():
  t,n,uv,m,area,ix,lamps=decode(name)
  for k in set(np.unique(m)).intersection(requested):
   mask=(m==k)&(area>.0001)&(n[:,0,2]>.8)
   if not mask.any():continue
   a,b=t[mask],uv[mask]
   for obj in entries:push(k.decode(),obj,a,b)
  if arrays:
   light=t[lamps].mean(1)
   rad=area[lamps]
   valid=t[ix]
   for item in entries:
    basis=spmatrix(item).astype('f')/M
    origin=np.asarray(item['origin'],'f')/M
    if len(valid):tri.append(valid@basis+origin)
    if len(light):sources.append(np.column_stack([light@basis+origin,rad]))
 return mats,np.concatenate(tri)if tri else None,np.concatenate(sources)if sources else np.empty((0,4),'f')
def names():return {f.stem[6:].encode()for f in TMP.glob('light_*.npy') if (ASSET/(f.stem[6:]+'.vtf')).exists()}
def summarize():
 seen=set()
 reports={}
 for key,packs in GROUPS.items():
  mats,_,lights=acquire(packs,names(),False)
  for name,records in mats.items():
   seen.add(name.encode())
   area,a=records[0];w,h=np.linalg.norm(a[:2],axis=1)
   print(key,name,len(records),round(w,2),round(h,2),round(float(area/(w*h)),3),round(float(a[2,2]),3),flush=True)
   reports[name]=dict(group=key,chunks=records)
 print('missing',names()-seen)
 writejs(OUT/'charts.json',reports)
if __name__=='__main__':summarize()
