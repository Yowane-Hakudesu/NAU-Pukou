"""A daylight atlas for the large architectural surfaces in gm_nau_pukou.

Coplanar triangle pairs share a chart. Tangent space, material coordinates,
directional radiance and local sky visibility all use metres, never Hammer
units. Preserve the original physical scale even on rotated facades.
"""
from daylight import *
SIZE=4096
STORE=DEV/'sunprints_east'
FAMILIES={
 'Deyi':'Deyi','Academy':'Academy','Council':'Council','College':'College',
 'Arena':'Arena','Refec':'Refec','IvoryGable':'College','ZeBuff':'College',
 'ZeLower':'Portal','Lime':'Academy','Cap':'Academy','Portal':'Portal','Paver':'Paver',
 'Edge':'Portal','StoneBorder':'Granite','Concrete':'Concrete','Granite':'Granite',
 'Slate':'Slate','Deck':'Deck','RedTile':'RedTile','MusicStone':'MusicStone',
 'WetSlate':'WetSlate','MossPaver':'MossPaver','Mosaic':'Mosaic','RoofZinc':'RoofZinc',
 'IvoryRoof':'IvoryRoof','RoofFelt':'Slate','Zinc':'RoofZinc','LightWall':'Academy',
 'Road':'Road','RoadGrey':'Road','Tarmac':'Road','Grass':'Grass','Clover':'Clover',
 'RoofGarden':'Clover','FloorLight':'Concrete','Terracotta':'RedTile'}
HERO=np.array([k in ['Deyi','Academy','Council','Refec','Arena','College','ZeBuff','IvoryGable','Lime','ZeLower','MusicStone','Deck','Mosaic','Portal','WetSlate'] for k in KEYS])
BASE=np.array([k in ['Edge','StoneBorder','Zinc','Concrete','FloorLight','Cap','RoofFelt']for k in KEYS])
IS_STREET=np.array([k in ['Granite','Paver','MossPaver','Deck','Road','RoadGrey','Tarmac','Grass','Clover','MusicStone','WetSlate','Mosaic'] for k in KEYS])
OK=np.array([k in FAMILIES for k in KEYS])
GRASS=np.array([k in ['Grass','Clover','RoofGarden']for k in KEYS])
def rects(T,U,K,ids,N,A):
 # Merge the overwhelmingly common quad split. Keep isolated triangles too.
 ok=np.zeros(len(T),bool);ok[ids]=True
 mask=(np.diff(ids)==1)&(K[ids[:-1]]==K[ids[1:]])
 i=ids[:-1][mask]
 if len(i):
  same=(T[i,:,None,:]==T[i+1,None,:,:]).all(axis=-1)
  norm=rowsum(N[i],N[i+1])
  full=(same.sum((1,2))==2)&(norm>.99996)
  i=i[full];same=same[full]
  # The original PBR space must be coherent across the diagonal.
  valid=np.logical_or(~same,np.linalg.norm(U[i,:,None,:]-U[i+1,None,:,:],axis=3)<.006).all((1,2))
  i=i[valid]
 pair=np.zeros(len(T),bool)
 for j in i:
  if j==0 or not pair[j-1]:pair[j]=True;ok[j+1]=False
 ix=np.flatnonzero(ok)
 jt=ix+pair[ix].astype('i')
 a,b,c=T[ix].transpose(1,0,2)
 e1=b-a;e2=c-a
 UV=U[ix]
 uv1=UV[:,1]-UV[:,0];uv2=UV[:,2]-UV[:,0]
 det=uv1[:,0]*uv2[:,1]-uv1[:,1]*uv2[:,0]
 n=N[ix]
 sign=np.where(det<0.,-1.,1.).astype('f')[:,None]
 ax=normalize(e1*uv2[:,1:]-e2*uv1[:,1:])*sign
 bad=(np.abs(det)<.00001)|(np.linalg.norm(ax,axis=1)<.99)
 if bad.any():
  # If the exporter did not author a UV, use an edge tangent and z-up.
  horizontal=np.cross(np.array([0,0,1.],'f'),n[bad])
  ax[bad]=normalize(np.where((np.abs(n[bad,2:])<.90),horizontal,e1[bad]))
 ay=normalize(np.cross(n,ax))*sign
 basis=np.stack([ax,ay],axis=1)
 P=np.stack([T[ix],T[jt]],axis=1)-a[:,None,None,:]
 projected=np.einsum('ijkm,ilm->ijkl',P,basis)
 lower=projected.min((1,2));ext=projected.max((1,2))-lower
 anchor=a+np.einsum('ij,ijk->ik',lower,basis)
 uv0=UV[:,0]+lower
 uv0[bad]=np.einsum('ij,ikj->ik',anchor[bad],basis[bad])
 rects=(projected-lower[:,None,None,:])/np.maximum(ext[:,None,None,:],.000001)
 filled=(A[ix]+(ix!=jt)*A[jt])/np.maximum(.00001,ext.prod(1))
 return ix,jt,n,basis,anchor,uv0,ext,rects,filled
def select(scene):
 charts=[];registry=[]
 for obj,T,K,U in scene.structural():
  kind=obj['group'].split('/')[0]
  if kind in ['back','street']:continue
  prime=kind=='library'
  hard=kind in ['water','gate']or any(t in obj['name']for t in ['水上音乐台','图书馆','体育馆','广场','西门','石台','润园山','旧校名石','驿站','博物馆','饮食','食堂','D-R10','D-Q13','审计楼','图文中心'])
  id=key(T,K)
  N,A=raw_norm(T)
  nz=N[:,2]
  limit=np.where(HERO[K],.27 if prime else .52 if hard else 1.15, .65 if prime else .55 if hard else 3.5)
  eligible=OK[K]&(A>=limit)&(nz>-.62)
  eligible&=(np.max(np.abs(T[:,:,:2]-ORIENT[:2]),axis=(1,2))<R/HU-.345)
  if not eligible.any():continue
  i,j,n,b,p,uv,ext,rect,fill=rects(T,U,K,np.flatnonzero(eligible),N,A)
  mat=K[i]
  w,h=ext.T
  # Do not spend the atlas budget on buried foundation shells and near-zero strips.
  valid=(fill>.315)&(np.minimum(w,h)>.158)&(np.maximum(w,h)<196.)
  if not valid.any():continue
  light=read(T,K)
  assert light is not None,id
  exposed=np.maximum(light[1][i].max(1),light[1][j].max(1))
  degree=np.maximum(light[0][i].max(1),light[0][j].max(1))
  top=n[:,2]>.76
  wall=(~top)&HERO[mat]
  paving=top&IS_STREET[mat]
  # The entire skirt below grade is irrelevant at normal viewing distance.
  peak=np.maximum(T[i,:,2].max(1),T[j,:,2].max(1))
  valid&=(peak>-.77)
  valid&=~((exposed<.061)&(degree<.1)&(np.minimum(w,h)>1.2))
  if not prime and not hard:
   valid&=~(BASE[mat]&~top&(np.minimum(w,h)<.38))
  px=np.select([wall,paving,top,BASE[mat]],[11.5,11.,6.5,7.],default=10.).astype('f')
  if hard:px=np.select([wall,paving,top,BASE[mat]],[19.,19.,11.,11.],default=13.).astype('f')
  if prime:px=np.select([wall,paving,top,BASE[mat]],[38.,33.,17.,24.],default=25.).astype('f')
  stripe=(np.minimum(w,h)<.64)&(np.maximum(w,h)>22.)
  px[stripe]*=.67
  if prime:px[(np.abs(n[:,2])<.25)&(w<14)&(np.minimum(w,h)>2.5)]=42.
  if '音乐台' in obj['name'] or '旧校名石'in obj['name']:px*=1.75
  if hard or prime:px[~(wall|paving)&(np.maximum(w,h)>60.)]=7.
  px[GRASS[mat]]=17.5 if hard else 9.
  if not prime:px[(exposed<.18)&(degree<.1)]*=.63
  pad=np.select([px>=30,px>=14],[7,5],default=3).astype('i')
  sz=(np.ceil(np.minimum(ext*px[:,None]+1,2896)).astype('i').clip(min=3)+pad[:,None]*2+3)//4*4
  size=np.stack([sz[:,0],sz[:,1]],axis=1)
  owner=len(registry)
  registry.append((id,len(T),obj['name']))
  priority=int(0 if prime else 1 if hard else 2)
  dic=dict(owner=np.full(len(i),owner,'i'),first=i,second=j,normal=n,axis=b,p=p,uv0=uv,ext=ext,rect=rect,mat=mat,wh=size,pad=pad,level=np.full(len(i),priority,'i'))
  charts.append({k:a[valid] for k,a in dic.items()})
 data={k:np.concatenate([d[k] for d in charts]) for k in charts[0]}
 return registry,data
def allocate(d):
 # Largest first, along block-aligned shelves. Portrait charts are transposed
 # in the destination, not in the world or in the albedo lookup.
 width,height=d['wh'].T
 turn=height>width
 w,h=np.maximum(width,height),np.minimum(width,height)
 xy=np.empty((len(w),2),'i');page=np.empty(len(w),'i')
 current=0
 for tier in sorted(np.unique(d['level'])):
  ix=np.flatnonzero(d['level']==tier)
  ids=ix[np.lexsort((-w[ix],-h[ix]))]
  start=current;bottom=[];shelves=[]
  for j in ids:
   W,H=int(w[j]),int(h[j])
   slot=None
   for sh in reversed(shelves):
    if sh[2]+W<=SIZE:slot=sh;break
   if slot is None:
    for k in range(len(bottom)):
     if bottom[k]+H<=SIZE:break
    else:k=len(bottom);bottom.append(0)
    slot=[k,bottom[k],0,H]
    bottom[k]+=H
    shelves.append(slot)
   xy[j]=slot[2],slot[1];slot[2]+=W
   page[j]=start+slot[0]
  current+=len(bottom)
  print('tier',tier,len(ix),'charts',len(bottom),'pages',round(np.sum(w[ix]*h[ix])/SIZE**2,2),'effective')
 d.update(xy=xy,page=page,turn=turn)
 return current
def plan(scene):
 STORE.mkdir(exist_ok=True,parents=True)
 registry,d=select(scene)
 length=allocate(d)
 np.savez(STORE/'charts.npz',**d)
 (STORE/'registry.json').write_text(json.dumps(registry,ensure_ascii=False),encoding='utf8')
 print(length,'atlases',len(registry),'objects',len(d['mat']),'charts')
 for lev in [0,1,2]:
  group=d['level']==lev
  used=np.bincount(d['mat'][group].astype('i'),d['wh'][group].prod(1)/1.e6,minlength=len(KEYS))
  print('Mpx',lev,', '.join(f'{KEYS[j]} {used[j]:.1f}'for j in used.argsort()[::-1][:18]))
 return registry,d
if __name__=='__main__':plan(World())

