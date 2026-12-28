"""Close- and middle-distance foliage for the walkable build.

The original sites, species, angles and nonuniform scales are used at every
level of detail. Mid-distance geometry is derived from the distribution of
leaves on each actual model. Rim leaves, the crown centres and branch joints
remain different between species; no rectangular roof is used at eye level.
"""
from green import *
from scipy.ndimage import gaussian_filter
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import cv2 as cv
cv.setNumThreads(1)
FAM=['tree_A','tree_B','shrubB','shrubC','shrubL']
SAMPLE=['shrub_02','shrub_01','island_tree_01','island_tree_01_leaves','island_tree_01_branches','tree_small_02_branches','tree_small_02_leaves','tree_small_02_trunk']
ROWS=8
def code(t):return int.from_bytes(t.encode('utf8'),'little')%2147483647
def rng(t):return np.random.default_rng(code(t))
def sizes(name):
 return 'bush' if name.startswith(('shrub','brush','topiary','orchardFruit')) else 'canopy' if name.startswith(('crown','tree_','taxodium')) else 'weeping' if name=='willow' else 'other'
def sprigs():
 # Analytic coverage atlas. The image is computed from curved petioles, leaf
 # outlines, midribs and lateral branches, in linear order from base to tip.
 g=rng('spring')
 r=g.uniform
 canvas=np.zeros((2048,2048,4),'u1')
 def spray(im,family,shade):
  # All tips point toward the upper edge. The root stays at bottom centre.
  def vein(p,q,rad,v):
   c=(int(v*.71),int(v*.56),int(v*.38),255)
   cv.line(im,tuple(np.rint(p).astype('i')),tuple(np.rint(q).astype('i')),c,max(1,round(rad)),cv.LINE_AA)
  def blade(p,a,len0,w,c):
   v=np.array([math.cos(a),math.sin(a)])*len0
   n=np.array([-math.sin(a),math.cos(a)])*w
   c*=r(.77,1.27)
   main=np.minimum(246,np.array([.771,.945,.563])*c)
   # Leaves bend along the sinusoidal centreline.
   t=np.linspace(0,1,9)[:,None]
   mid=p+t*v+np.sin(t*math.pi)*r(-.346,.346)*n
   width=(np.sin(math.pi*t**.913)**.978 if family==1 else np.sin(math.pi*t**.928)**.737)
   for side in (-1,1):
    edge=mid+n*width*side*g.uniform(.893,1.09,width.shape)
    pts=np.rint(np.concatenate([mid,edge[::-1]])).astype('i')
    col=tuple((main*r(.847,1.163)).clip(0,255).astype('i').tolist())+(255,)
    cv.fillPoly(im,[pts],col,cv.LINE_AA)
   cv.polylines(im,[np.rint(mid[1:-2]).astype('i')],False,tuple((main*1.197).clip(0,255).astype('i').tolist())+(255,),1,cv.LINE_AA)
  def twig(p,q,w=4,depth=1):
   l=np.linalg.norm(q-p)
   a=math.atan2(q[1]-p[1],q[0]-p[0])
   vein(p,q,w,101.)
   if depth>0:
    for j in range(8):
     h=.092+j*.096+r(-.014,.014)
     z=p*(1-h)+q*h
     b=a+(-1 if j%2 else 1)*r(.586,1.131)
     f=l*r(.27,.52)*(1.14-h*.624)
     if family==1:
      b=a+(-1 if j%2 else 1)*r(.267,.67);f*=1.056
     end=z+np.array([math.cos(b),math.sin(b)])*f
     twig(z,end,w*.57,depth-1)
   count=6 if family in (1,2) else 5
   for j in range(count*2+1):
    t=.28+(.702*j/(count*2)) if depth==0 else .51+.49*j/(count*2)
    start=p*(1-t)+q*t
    b=a+(-1 if j%2==0 else 1)*r(.588,1.24)
    if family==1:b=a+(-1 if j%2==0 else 1)*r(.357,.58)
    if family==2:b=a+(-1 if j%2==0 else 1)*r(.29,.82)
    if j==count*2:b=a
    size=r(.683,1.24)*(25 if family==0 else 31 if family==1 else 25 if family==2 else 23)
    width=size*r(.116,.177) if family==1 else size*r(.086,.125) if family==2 else size*r(.257,.379) if family==0 else size*r(.31,.41)
    blade(start,b,size,width,shade*(.913+.22*t))
  twig(np.array([128.,249.]),np.array([r(91,165),r(34,55)]),4.,1)
 for j in range(8):
  for i in range(8):
   spray(canvas[j*256:j*256+256,i*256:i*256+256],j//2,148+39*(i%2)+12*(j%2))
 a=cv.resize(canvas,(1024,1024),interpolation=cv.INTER_AREA)
 return a
def resize_alpha(a):
 rgb=a[:,:,:3].astype('f')
 alpha=a[:,:,3].astype('f')/255.
 valid=alpha>.533
 for i in range(4):
  enlarged=cv.dilate(valid.astype('u1'),np.ones((3,3),'u1')).astype(bool)
  mask=valid.astype('f')
  col=cv.blur(rgb*mask[:,:,None],(3,3))/np.maximum(.01,cv.blur(mask,(3,3)))[:,:,None]
  use=enlarged&~valid
  rgb[use]=col[use]
  valid=enlarged
 a[:,:,:3]=np.rint(rgb).clip(0,255).astype('u1')
 return a
def bake_tiles():
 names=json.loads((TMP/'botanics.json').read_bytes())
 layers=[]
 for name in SAMPLE:
  material=names[name]
  val=np.array(Image.open(TEX/'Flora'/Path(material['diff']).name).convert('RGBA'))
  assert val.shape==(1024,1024,4)
  if material['alpha']:
   val[:,:,3]=np.asarray(Image.open(TEX/'Flora'/Path(material['alpha']).name).convert('L'))
  layers.append(val)
 layers.append(resize_alpha(sprigs()))
 with (OUT/'foliage.rgba').open('wb') as f:
  for a in layers:f.write(a.tobytes())
 print('Botanical surfaces',len(layers),flush=True)
def visibility(p,leaf,size,sub):
 low=leaf.min(0);high=leaf.max(0)
 point=(leaf-low)/size*34.+1.
 dims=np.maximum(3,np.ceil(point.max(0)).astype('i')+2)
 vox=np.zeros(tuple(dims),'f')
 np.add.at(vox,tuple(np.rint(point).astype('i').T),1.)
 soft=gaussian_filter(vox,1.726)
 soft=soft/np.maximum(.0001,np.percentile(soft[soft>soft.max()*.05],89))
 top=soft[:,::-1,:].cumsum(1)[:,::-1,:]
 shadow=soft*.46+top*.078
 ijk=np.rint((p-low)/size*34.+1.).astype('i').clip([0,0,0],dims-1)
 t=shadow[tuple(ijk.T)]
 alt=((p[:,1]-low[1])/max(.025,high[1]-low[1])).clip(0,1)
 return ((.638+.36*alt)*np.exp(-.84*t)+.087).clip(.206,1.).astype('f')
def prep_part(k,p,n,u,f):
 if u is None:u=np.zeros((len(p),2),'f')
 if k.startswith('Leaf')and len(p)%4==0 and len(p)==len(f)*2:
  # Parametric midrib coordinates for individual leaves.
  u=np.tile(np.array([[.5,1.],[1.,.49],[.5,.0],[.0,.49]],'f'),(len(p)//4,1))
 if k=='Bark':
  # UV scale of tree prototypes is one metre; at runtime they are 7–16 m high.
  u=u*4.875
 return p,n,u,value(k,len(p)),f
def bark(k,p,n,u,f):
 if k=='TreePaint' or len(f)<1470:return prep_part(k,p,n,u,f)
 # Keep the trunk and structural branches. For distal twig geometry use
 # the petioles drawn into the intermediate leaf clusters.
 tri=p[f]
 area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
 if len(f)>2300:
  selected=area>=np.percentile(area,74)
  return cut(*prep_part(k,p,n,u,f)[:4],f[selected])
 return prep_part(k,p,n,u,f)
def real_part(key,j,p,n,u,f,kind):
 # Keep UV seams intact on the five scanned CC0 plants. Very dense scans
 # use a stratified subset of connected blades with area compensation.
 slot=SAMPLE.index(kind)
 if 'leaves' in kind or kind.startswith('shrub'):
  if len(f)>200000:
   graph=csr_matrix((np.ones(len(f)*3,'u1'),(f.ravel(),np.roll(f,1,axis=1).ravel())),(len(p),len(p)))
   count,b=connected_components(graph,directed=False)
   r=rng('blades'+key)
   keep=r.random(count)<.284
   sel=keep[b[f[:,0]]]
   counts=np.maximum(1,np.bincount(b))
   means=np.column_stack([np.bincount(b,t)/counts for t in p.T]).astype('f')
   enlarged=p+(p-means[b])*.694
   p,n,u,_,f=cut(enlarged,n,u,value('Leaf0',len(p)),f[sel])
 val=np.ones((len(p),2),'f')
 val[:,0]=400+slot
 if kind=='tree_small_02_branches':
  val[:,0]=KEYS.index('Bark');u=(p[:,:2]+p[:,2:3]*.7)*5.
 return p,n,u,val,f
def q_group(p,n,u,v):
 i=np.arange(len(p)//4,dtype='i')[:,None,None]*4+np.array([[0,1,2],[0,2,3]],'i')[None,:,:]
 return p,n,u,v,i.reshape(-1,3)
def clustered(name,samples,size):
 # Fit clusters to the source foliage in true XYZ; optional low-polygon
 # double sides face many different angles, never a single billboard normal.
 r=rng('spring-'+name)
 family=1 if name=='willow' else 2 if name in ('taxodium','conifer') else 3 if sizes(name)=='bush' else 0
 shrub=family==3
 stride=size*(.115 if shrub else .075 if family==2 else .097 if family==1 else .1014)
 lo=samples.min(0)
 reg=((samples-lo)/stride).astype('i')
 z=reg[:,0]*4096+reg[:,1]*64+reg[:,2]
 _,q=np.unique(z,return_inverse=True);cnt=np.bincount(q)
 cent=np.stack([np.bincount(q,t)/cnt for t in samples.T],axis=1)
 usable=(cnt>=np.maximum(2,np.median(cnt)*.17))
 if not usable.any():usable[:]=True
 cent=cent[usable]
 if len(cent)>310:cent=cent[r.choice(len(cent),310,replace=False)]
 m=4 if not shrub else 3
 centers=np.repeat(cent,m,axis=0)
 h=len(centers)
 phi=r.uniform(0,6.28318,(len(cent),1))+np.arange(m)*2.399963
 phi=phi.ravel()
 alt=r.uniform(-.64,1.265,h)
 if family==1:alt=r.uniform(-1.521,-.82,h)
 if family==2:alt=r.uniform(-.52,.641,h)
 d=np.column_stack([np.cos(phi)*np.cos(alt),np.sin(alt),np.sin(phi)*np.cos(alt)])
 side=np.column_stack([-np.sin(phi),np.zeros(h),np.cos(phi)])
 tilt=r.uniform(-1.076,1.076,h)
 b=side*np.cos(tilt)[:,None]+np.cross(d,side)*np.sin(tilt)[:,None]
 centre=centers+r.uniform(-.411,.411,(h,3))*stride
 length=r.uniform(1.42,2.44,h)*stride
 width=length*r.uniform(.79,1.325,h)
 if family==1:length*=1.451
 if family==2:width*=.777
 basis1=d*length[:,None]
 basis2=b*width[:,None]
 a=centre-.432*basis1
 c=a+basis1
 p=np.stack((a-basis2*.5,a+basis2*.5,c+basis2*.5,c-basis2*.5),axis=1).reshape(-1,3).astype('f')
 normal=normalise(np.repeat(np.cross(d,b),4,axis=0)).astype('f')
 col=r.integers(0,8,h)
 row=family*2+r.integers(0,2,h)
 uv=np.array([[.008,.992],[.992,.992],[.992,.008],[.008,.008]],'f')
 u=((uv[None,:,:]+np.stack([col,row],axis=1)[:,None,:])*.125).reshape(-1,2).astype('f')
 mat=np.ones((len(p),2),'f');mat[:,0]=408.+family
 return q_group(p,normal,u,mat)

def make_species(a,proto,key):
 fine=[];normal=[];leaves=[]
 if key in FAM:
  with np.load(TMP/(key+'.npz')) as pkg:
   for j,k in enumerate(pkg['keys']):
    p,n,u,f=(pkg[field+str(j)]for field in ['P','N','U','F'])
    q=real_part(key,j,p,n,u,f,k)
    fine.append(q)
    if k.startswith('shrub')or 'leaves'in k:leaves.append(q[0])
    elif 'branches' not in k:normal.append(q)
 else:
  for k,p,n,f,u,c in faces(a,proto[key]):
   fine.append(prep_part(k,p,n,u,f))
   if k.startswith('Leaf'):leaves.append(p)
   elif k in ['TreePaint','Bark']:normal.append(bark(k,p,n,u,f))
   elif k not in ('Twig','Bamboo'):normal.append(prep_part(k,p,n,u,f))
 if not leaves:raise ValueError(key)
 samples=np.concatenate(leaves)
 size=np.max(np.ptp(samples,axis=0))
 if key in ('palm','fan_palm','conifer'):normal=fine
 else:normal.append(clustered(key,samples,size))
 high=batch(fine)
 mid=batch(normal)
 def adorn(g):
  p,n,u,v,f=g
  vis=visibility(p,samples,size,key)
  mat=v[:,0]
  result=v.copy();result[:,1]=vis
  if key.startswith('tree_') or key.startswith('shrub'):
   # Contain the brightest lateral leaf planes.
   result[:,1]*=.913
  if key=='willow':
   result[:,1]*=.96
  return p,n,u,result,f
 return adorn(high),adorn(mid)
def database():
 a=Archive()
 proto={o['name']:o for o in a.objects if o['group']=='proto'}
 t=Glb('Trees')
 w=AssetWriter('Botany')
 for i,head in enumerate(t.meshes):
  key=head['name']
  if first(key)is None:continue
  hi,me=make_species(a,proto,key)
  kind=sizes(key)
  shader='sprig' if key in FAM else 'leaf'
  info={'species':key,'kind':kind,'lod':0}
  print(key,len(hi[4]),len(me[4]),flush=True)
  w.mesh(key,hi,shader,0,True,layer=256,meta=info)
  w.mesh(key+'_mid',me,'sprig',0,True,layer=512,meta=dict(info,lod=1))
  del hi,me
 w.done()
def forest():
 w=AssetWriter('Groves')
 chunks=defaultdict(list);lookup=[];fields=[]
 for tag in ('Horizon','Trees'):
  a=Glb(tag)
  for i,m in enumerate(a.meshes):
   label=m['name'];key=first(label)
   if key is None:continue
   T=a.poses(i)
   simple=label.startswith('ridge')or tag=='Horizon'
   if simple:T[:,:,:3]*=np.array([1.24,1.07,1.24],'f')[None,None,:]
   shrub=sizes(label)=='bush'
   kind='ridge' if simple else 'shrub' if shrub else 'tree'
   s=522. if simple else 94. if not shrub else 73.
   part=card(key,simple)
   packed=T.copy()
   if label=='topiary':packed[:,:,:3]*=np.array([1.83,1.862,1.77],'f')[None,None,:]
   if shrub and label!='topiary':
    packed[:,:,:3]*=np.array([1.09,1.14,1.09],'f')[None,None,:]
   ids=np.zeros(len(T),dtype='f')
   if not simple:
    k=len(lookup)
    lookup.append(label)
    offset=sum(len(g)for g in fields)
    ids+=np.arange(len(T))+offset+1
    fields.append(np.column_stack([np.full((len(T),1),k,'f'),T.reshape(-1,12)]))
   for j,ix in group(cell(T[:,:,3],s)):
    p,n,u,v,f=transformed(part,packed[ix])
    # Pack a stable instance index into the far impostor to make changes
    # synchronized across the color, shadow and mirror views.
    kind_slot=v[:,0]+4*np.floor(v[:,1])+.884*np.mod(v[:,1],1.)
    v[:,0]=kind_slot
    v[:,1]=np.repeat(ids[ix],len(part[0]))
    chunks[kind,j].append((p,n,u,v,f))
 for (kind,j),groups in sorted(chunks.items()):
  w.mesh(kind+'_'+str(j),batch(groups),'grove',311 if kind=='shrub' else 0,casts=kind!='ridge',layer=64 if kind=='ridge' else 128,meta={'kind':kind})
 w.done()
 for k in ['canopy','crown_top']:
  shutil.copyfile(WORK/'mapdev'/(k+'.png'),OUT/(k+'.png'))
 mat=np.concatenate(fields).astype('<f4')
 put_data('stems.json',{'index':lookup,'count':len(mat),'width':256,'height':math.ceil((len(mat)+1)/256)})
 with (OUT/'stems.dat').open('wb') as f:
  put(f,mat.ravel(),32)
 print('Swapping',len(mat),'trees, hedge and bush centres')
if __name__=='__main__':
 if 'atlas' in sys.argv or len(sys.argv)==1:bake_tiles()
 if 'species' in sys.argv or len(sys.argv)==1:database()
 if 'batch' in sys.argv or len(sys.argv)==1:forest()

