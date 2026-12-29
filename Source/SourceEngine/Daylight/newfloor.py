"""Procedural finish over a contact bake. Lights and geometry remain aligned across
all triangles of a storey, including polygon cutouts for stair cores."""
from cfg import *
def joints(u,v,width=.004):
 return np.minimum(abs(u-np.round(u)),abs(v-np.round(v)))<width
def tonefield(x,y,kind,res,rng):
 x=x.astype('f');y=y.astype('f')
 seed=rng.normal(0,1.8,x.shape).astype('f')
 def rand(u,v):return np.mod(np.sin(np.floor(u)*13.1313+np.floor(v)*3.9345)*63.291,.94)-.47
 def fill(a):return np.clip(a,0,254).astype('f')
 if kind in ['gym','pine','desk']:
  V=y/.116
  U=(x+1.29*(np.floor(V)%3)+rand(1.,V)*.51)/1.881
  grain=2.92*np.sin(V*15+np.cos(U*2.3)*2)+3.27*np.sin(V*18.72+np.cos(U*2.75))
  shade=seed+22*rand(U,V)+grain-(np.abs(V-np.round(V))<.057)*17.8-(np.abs(U-np.round(U))<.0057)*12
  base=[220,172,113]if kind=='gym'else [188,150,104]
  if kind=='gym':
   border=np.maximum(abs(x)-14.41,abs(y)-7.92)>.105
   base=np.where(border[:,:,None],np.array([67,117,133]),base).astype('f')
 elif kind=='volleyball':
  # Two colour sprung courts in the Qin hall, lines integrated in the finish.
  u=np.abs(abs(x)-6.017);v=abs(y)
  panel=(u<4.521)&(v<9.024)
  V=y/.153
  shade=seed*.8+6*rand((x+(np.floor(V)%3)*.72)/1.801,V)+1.61*np.sin(V*7.278+np.sin(x*1.168))
  shade-=8*(abs(V-np.round(V))<.041)
  base=np.where(panel[:,:,None],[226,143,82],[63,151,149]).astype('f')
  paint=(panel&((abs(v-3.019)<.028)|(v<.026)|(u>4.464)|(v>8.966)))|((abs(v-3.019)<.029)&(u>4.52)&(u<5.441)&(np.mod(u,.323)<.173))
  base[paint]=[252,249,229]
  shade+=np.exp(-.163*(u-2.)**2-((y-6.)*.193)**2)*6.
 elif kind=='assembly':
  U=x/2.083;V=y/2.083
  shade=seed-8*joints(U,V,.006)+5*rand(U,V)
  band=(abs(y)<.702)
  edge=(abs(abs(y)-.71)<.044)|(abs(abs(y)-10.512)<.069)|(abs(abs(x)-18.946)<.069)
  base=np.where(band[:,:,None],[139,44,45],[165,190,205]).astype('f')
  base[edge]=[203,179,136]
 elif kind in ['dorm','frontdesk']:
  # Cool graphite tiles in the outdoor gallery. Carry the same module through
  # the fire door and the entrance vestibule. Subtle aggregate, square seams.
  U=x/.604;V=y/.604
  travel=np.minimum(1.,np.abs(np.sin(U*2.766+V*1.543))*.243)
  shade=seed*1.121+3.646*rand(U,V)+2.632*np.cos(14*V+3.671*U)
  shade+=1.27*np.sin(11.47*V+7.83*U)+travel*14.853
  shade-=joints(U,V,max(.008,res*.551))*17.
  if kind=='dorm':base=[85,99,109]
  else:
   base=np.zeros(x.shape+(3,),'f')+[122.,133.,141.]
   for s,c in [(-1,[204.,65.,55.]),(1,[36.,89.,174.])]:
    dx=np.abs(x-9.63-s*.696)
    v=(((-s*y)+.19) % 1.448)-.721
    a=((dx<.043)&(abs(v)<.193))|((v>.073)&(v<.296)&(dx<( .312-v)*.624))
    base[a&(y> -10.341)]=c
   for j in [-10.553,-12.135]:
    base[(np.abs(y-j)<.043)&(x<8.629)]=[35.,94.,170.]
 elif kind=='terrazzo':
  shade=seed*2.08+6*rand(x/.018,y/.021)-21*joints(x/1.2,y/1.2,max(.004,res*.341))
  base=[186,182,173]
 elif kind in ['paving','slate']:
  U=x/1.14+.5*(np.floor(y/.61)%2);V=y/.61
  shade=seed*1.72+13*rand(U,V)-29*joints(U,V,max(.006,res*.44))
  base=[180,174,163] if kind=='paving'else[91,95,98]
 else:
  W=.812 if kind=='dining'else 1.05
  U=x/W;V=y/W
  u=U%1;v=V%1
  grain=1.6*np.sin(x*.82+y*1.2)+1.85*np.sin(x*1.372-y*1.94)
  vein=np.cos(9.71*v+6.28*u+2.39*rand(U,V)+np.sin(v*8-u*12)*.18+np.sin(u*35)*.083+seed*.025)
  shade=seed*.88+9*rand(U,V)+grain-7*np.maximum(0.,vein)**10
  shade-=joints(U,V,max(.005,res*.34))*21
  base=[215,211,199]if kind=='dining' else [197,188,169]
  if kind=='dining':
   # Double black marble inlay and the four diamonds directly beneath the hall.
   X=x-3.57;Y=y+18.82
   U=(X+Y)*.70710678;V=(X-Y)*.70710678
   width=np.abs(np.abs(np.minimum(np.abs(U),np.abs(V))-.187)-.032)
   motif=(abs(X)<1.884)&(abs(Y)<1.884)
   line=((np.abs(np.abs(U)-.125)<.068)|(np.abs(np.abs(V)-.125)<.068))&~motif
   diamond=(abs(np.abs(X)-1.193)+abs(Y)<.599)|(abs(np.abs(Y)-1.193)+abs(X)<.599)
   path=np.minimum(np.abs((x+6.03)%11.825-5.912),np.abs((y+5.735)%14.2-7.10))
   dark=np.where((Y<9.1)&(abs(X)<13.464),line|diamond,np.abs(path-.109)<.045)
   base=np.where(dark[:,:,None],[44,44,46],[223,218,203]).astype('f')
   p=np.exp(-((np.maximum(abs(X)-3.517,0)*.722)**2+((Y+.51)*.299)**2))
   shade+=13.8*p
 return fill(base+shade[:,:,None])
def bakefloor(tr,name,z,rect,kind,w,h,density=9,tone=1.):
 x,y,X,Y=rect
 width=X-x;length=Y-y
 l=max(16,min(w,round(width*density)));j=max(16,min(h,round(length*density)))
 f=TMP/('light_'+name+'.npy')
 if tr is None:flux=np.ones((j,l),'f')
 elif '--fastfloor' in sys.argv and f.is_file():
  flux=np.load(f)
 else:
  flux=np.zeros((j,l),'f')
  for i in range(0,j,61):
   sl=slice(i,i+61)
   a,b=np.meshgrid(x+(np.arange(l,dtype='f')+.5)*width/l,Y-(np.arange(j,dtype='f')[sl]+.5)*length/j)
   points=np.stack([a,b,np.full_like(a,z+.022)],2).reshape(-1,3)
   n=np.zeros_like(points);n[:,2]=1.
   ao=tr.ambient(points,n,steps=19,reach=3.73)
   sky=tr.visible(points,reach=70)
   fill=np.sqrt(.287+.583*ao+.438*sky)
   flux[sl]=fill.reshape(a.shape)
  np.save(f,flux)
 shade=cv2.resize(cv2.GaussianBlur(flux,(5,5),.79),(w,h),interpolation=cv2.INTER_CUBIC)
 pic=np.empty((h,w,3),'B')
 rng=np.random.default_rng(37451)
 for i in range(0,h,120):
  s=slice(i,i+120)
  a,b=np.meshgrid(x+(np.arange(w,dtype='f')+.5)*width/w,Y-(np.arange(h,dtype='f')[s]+.5)*length/h)
  rgb0=tonefield(a,b,kind,max(width/w,length/h),rng)
  pic[s]=np.clip(rgb0*(shade[s]*tone)[:,:,None],5,250)
 if kind=='gym':
  # Draw the archive's paint exactly once, on the same texels as the maple boards.
  from kit import art,KEYS
  source=art('arena')
  t,k,_=source.tris(source.a.objects[26],False)
  for mat,col in [('CourtBlue',(29,80,145)),('CourtWhite',(250,248,235))]:
   q=t[k==KEYS.index(mat)]
   q=q[np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2]>1.e-8]
   pix=(q[:,:,:2]-[x,Y])*[w/width,-h/length]
   for u in np.round(pix*16).astype('i'):
    cv2.fillConvexPoly(pic,u,col,lineType=cv2.LINE_AA,shift=4)
 if kind=='badminton':
  # Doubles, singles and service lines on sprung vinyl.
  court=np.zeros((h,w),'B')
  def P(u,v):return round((u-x)*w/width),round((Y-v)*h/length)
  for s in (-1,1):
   for b in (2.59,3.05):cv2.line(court,P(b*s,-6.7),P(b*s,6.7),255,4)
   for v in (1.98,5.94,6.70):cv2.line(court,P(-3.05,s*v),P(3.05,s*v),255,3)
   cv2.line(court,P(0,s*1.98),P(0,s*6.7),255,4)
  pic=np.clip(pic.astype('f')*[.211,.627,.481],0,255).astype('B')
  pic[court>0]=[243,243,212]
 if tr is None:return pic
 vtf(ASSET/name,pic,True,True)
 gloss=.027 if kind in ['dining','gym','dorm','frontdesk']else .011
 opts={'$model':1,'$nocull':1,'$basetexture':'nau/'+name,'$surfaceprop':'wood' if kind in ['gym','pine']else 'tile',
 '$detail':'nau/grain','$detailscale':round(width/3.2,2),'$detailblendfactor':'.105','$detailblendmode':0,
 '$envmap':'nau/rz_cube','$envmaptint':f'[{gloss} {gloss} {gloss}]'}
 vmt(ASSET/name,'UnlitGeneric',opts)
 print('Finish',name,w,h,'bake',l,j,round(float(shade.mean()),2),flush=True)
