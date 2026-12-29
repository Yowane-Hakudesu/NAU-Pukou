"""Timber walk over the lake by Jingxiu; sun, weathering and plank joints in
a single opaque surface. No separate hairline meshes sharing its depth."""
from shadeland import *
ANGLE=64.
ORIGIN=np.array([62.612,-86.716])
SPAN=np.array([56.,14.478])
NX,NY=4096,1024
def bridge(T,N,U,J,G,B,mask):
 m=(G==370)&(N[:,0,2]>.93)&(T[:,:,2].mean(1)/M>1.163)
 top=m&(B==KEYS.index('Deck'))
 # The former narrow 1 mm lines are authored directly into the timber.
 mask&=~(m&(B==KEYS.index('Twig')))
 if top.any():
  J=J.astype('S46')
  p=((T[top]/M)@rot(-ANGLE))[:,:,:2]
  uv=(p-ORIGIN)/SPAN
  assert uv.min()>.001 and uv.max()<.999,(uv.min(),uv.max())
  U[top]=uv
  J[top]=b'n2_boardwalk'
 return J
def grid(a,b):
 return np.meshgrid(ORIGIN[0]+(np.arange(NX,dtype='f')+.5)*(SPAN[0]/NX),ORIGIN[1]+(1.-(np.arange(a,b,dtype='f')+.5)/NY)*SPAN[1])
def light(scene,side,w,h,project,rx,ry,tag):
 path=TMP/(tag+'_sun.npy')
 if path.is_file()and '--force'not in sys.argv:return np.load(path)
 u=(np.arange(w,dtype='f')+.5)/w
 v=1.-(np.arange(h,dtype='f')+.5)/h
 shade=np.empty((h,w,2),'f')
 for j in range(0,h,24):
  sl=slice(j,j+24)
  t=project(*np.meshgrid(u,v[sl]))
  vis,depth=sunlight(scene,t)
  shade[sl,:,0]=vis.reshape(-1,w);shade[sl,:,1]=depth.reshape(-1,w)
 near=cv2.GaussianBlur(shade[:,:,0],(0,0),max(.8,.017*w/rx),sigmaY=max(.88,.017*h/ry))
 far=cv2.GaussianBlur(shade[:,:,0],(0,0),.121*w/rx,sigmaY=.121*h/ry)
 k=np.clip(cv2.GaussianBlur(cv2.dilate(shade[:,:,1],np.ones((7,7),'B')),(0,0),4.84)*.081,0.,1.)
 shadow=near+(far-near)*k
 U=u.reshape(-1,side).mean(1);V=v.reshape(-1,side).mean(1)
 ao=np.empty((h//side,w//side),'f')
 for j in range(0,len(V),57):
  sl=slice(j,j+57)
  t=project(*np.meshgrid(U,V[sl]))
  ao[sl]=ambient(scene,t,24,3.64).reshape(-1,len(U))
 ao=cv2.resize(cv2.GaussianBlur(ao,(0,0),.702),(w,h),interpolation=cv2.INTER_CUBIC)
 out=np.clip(np.rint(np.dstack([shadow,ao])*255.),0,255).astype('B')
 np.save(path,out)
 return out
def bake(scene,folder):
 name='n2_boardwalk'
 def project(u,v):
  t=(np.stack([u.ravel(),v.ravel()],1)*SPAN+ORIGIN)
  return (np.c_[t,np.full(len(t),1.197)]@rot(ANGLE)).astype('f')
 map0=light(scene,4,NX,NY,project,*SPAN,'shoredeck')
 raw=np.empty((NY,NX,3),'B')
 timber=terrain2.material('Deck',1024)
 loc=np.array([[101.425,22.822],[107.502,30.037],[105.706,44.33],[115.421,51.547],[126.233,68.785]])
 line=(np.c_[loc,np.zeros(len(loc))]@rot(-ANGLE))[:,:2]
 # Simulated short boards run across each of four structural spans.
 # The long seams follow the change of direction at the pier heads.
 for i in range(0,NY,64):
  sl=slice(i,i+64)
  x,y=(z.astype('f')for z in grid(i,i+64))
  fx=np.zeros_like(x);fy=fx.copy();seam=fx.copy()
  best=np.full_like(x,1000.)
  for j,(a,b)in enumerate(zip(line,line[1:])):
   d=b-a;L=np.linalg.norm(d)
   r=(x-a[0])*d[0]/L+(y-a[1])*d[1]/L
   s=(y-a[1])*d[0]/L-(x-a[0])*d[1]/L
   loss=s*s+np.maximum(0.,abs(r-L*.5)-L*.5)**2
   use=loss<best
   best[use]=loss[use]
   fx[use]=r[use];fy[use]=s[use]
   seam[use]=np.minimum(abs(r[use]),abs(L-r[use]))
  k=fx/.1595
  block=np.floor(k)
  t=fy*.329+.5*(block%2)+.247
  seed=np.remainder(block*139.46+np.floor(t)*177.86,1024.)
  g=cv2.remap(timber,(seed+fx*371.27)%1024.,(fy*185.7+seed*1.43)%1024.,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype('f')
  grain=.91+.056*np.cos(seed*.637)+.047*np.sin(seed*.0529)
  # Screw heads, individual board ends and the joint between boards.
  grain-=np.clip(1.-np.abs(k-k.round())*16.,0.,1.)*.42
  grain-=np.clip(1.-np.abs(t-t.round())*234.,0.,1.)*.259
  pins=((abs(t-t.round())-.021)**2+(.057*(abs(k-k.round())-.238))**2)<.000028
  grain[pins]*=.624
  tone=(g*.709+g.mean(2,keepdims=True)*.291)*[.996,1.,1.08]+[7.,8.,9.]
  raw[sl]=np.clip(tone*grain[:,:,None],0,255).astype('B')
 pic=tint(raw,map0,sky=(.637,.698,.773),sun=(1.115,1.057,1.),ao=.639)
 Image.fromarray(pic).save(PREVIEW/(name+'.jpg'),quality=92)
 vtf(folder/name,pic,clamp=True)
 vmt(folder/name,'UnlitGeneric',{'$basetexture':'nau/'+name,'$nocull':1,'$model':1,'$surfaceprop':'wood','$detail':'nau/grain','$detailscale':19,'$detailblendfactor':'.082','$detailblendmode':0})
 print('Shore deck',name,years(),flush=True)
def pier(scene,folder):
 # The image on the spawn platform uses exactly the same vertices and
 # board spacing as the existing mesh. Recompute the incident light in situ.
 from plaza import x0,y0,rx,ry
 def project(u,v):
  X,Y=x0+u.ravel()*rx,y0+v.ravel()*ry
  t=np.stack([X+3.25,Y,np.full(len(X),1.286)],1)@rot(45)
  from city import frame
  return (frame(521,t)/M).astype('f')
 w=4096;h=2048
 fields=light(scene,4,w,h,project,rx*.775,ry*.775,'pier_new')
 grain=terrain2.material('Deck',1024)
 out=np.empty((h,w,3),'B')
 for i in range(0,h,64):
  sl=slice(i,i+64)
  X,Y=np.meshgrid(x0+rx*(np.arange(w,dtype='f')+.5)/w,y0+ry*(1-(np.arange(i,i+64,dtype='f')+.5)/h))
  layer=np.floor((Y+194.544)*117./17.237)
  board=np.floor((X+15.528+4.996-1.863-(layer%4)*.918)/4.996)
  v=np.remainder(layer*129.31+board*73.52,1024.)
  g=cv2.remap(grain,((Y*294.1+v)%1024).astype('f'),((X*211.+v*2.1)%1024).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype('f')
  wood=(g*.78+g.mean(axis=2,keepdims=True)*.22)*[.909,1.023,1.144]+[6,9,12]
  out[sl]=np.clip(wood*(.961+.034*np.sin(v*.193))[:,:,None],0,255)
 pic=tint(out,fields,ao=.558)
 Image.fromarray(pic).save(PREVIEW/'pier_wood_new.jpg',quality=93)
 vtf(folder/'pier_wood',pic,clamp=True)
 print('Spawn pier',years(),flush=True)
if __name__=='__main__':
 scene=Scene()if not all((TMP/(k+'_sun.npy')).is_file() for k in ['pier_new','shoredeck']) or '--force'in sys.argv else None
 folder=ASSET if '--install'in sys.argv else PREVIEW
 bake(scene,folder)
 pier(scene,folder)
