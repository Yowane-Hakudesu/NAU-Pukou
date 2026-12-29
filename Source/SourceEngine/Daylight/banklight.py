"""Riverside walkway, flared aprons and bridges. Compute irradiance in
world space for each strip before rasterizing the sloping abutments."""
from shadeland import *
import bankplan as b
BREAKS=[508.,571.,647.,716.,790.]
START=4.52
END=29.94
NX=1024;NY=2048
BORDER=8
def coords(a,c,y0,y1):
 i=np.searchsorted(BREAKS,(y0+y1)*.5)-1
 assert i>=0 and y0>=BREAKS[i]-.001 and y1<=BREAKS[i+1]+.001
 def uv(d,y):return [(BORDER+(NX-2*BORDER)*(d-START)/(END-START))/NX,(BORDER+(NY-2*BORDER)*(y-BREAKS[i])/(BREAKS[i+1]-BREAKS[i]))/NY]
 return [uv(a,y0),uv(c,y0),uv(c,y1),uv(a,y1)],'n2_bankday'+str(i)
def frame(index):
 base=BREAKS[index];width=BREAKS[index+1]-base
 def world(u,v):
  y=(NY-BORDER-v)*(width/(NY-2*BORDER))+base
  d=(u-BORDER)*((END-START)/(NX-2*BORDER))+START
  return d,y
 return world
def geometry(d,y):
 z=np.full_like(d,.069)
 # Store the same edge interpolation as the model, in campus-height units.
 def line(a,c,h,k):return np.clip((d-a)/(c-a),0.,1.)*(k-h)+h
 z[d<6.618]=.127
 z[d<5.409]=.164
 z[(d>=6.618)&(d<10.493)]=.151
 z=np.where((d>=10.493)&(d<b.WATER_A-.432),line(10.493,b.WATER_A-.432,.116,-.103),z)
 z[(d>=b.WATER_A-.432)&(d<b.WATER_A)]=.017
 z[(d>=b.WATER_A)&(d<b.WATER_B)]=-.72
 z[(d>=b.WATER_B)&(d<b.WATER_B+.456)]=.071
 z=np.where((d>=b.WATER_B+.456)&(d<23.148),line(b.WATER_B+.456,23.148,-.092,.071),z)
 z[(d>=23.148)&(d<23.359)]=.114
 touch=np.zeros_like(d,'B')
 for c in b.CROSS:
  t=abs(y-c);m=t<b.half(c)
  z[m]=.081;touch[m]=1
  if c in b.AVENUES:
   walk=m&(t>=b.half(c)-b.WALK)
   z[walk]=.222;touch[walk]=2
 z=np.where(d>=28.017,line(28.017,29.453,np.where(touch>0,.081,.069),-.051),z)
 return z,touch
def positions(d,y):
 z,_=geometry(d,y)
 q=np.stack([b.road(y)+d,y,b.height(y)+z+.039],-1)
 return (xyz(q.reshape(-1,3))/M).astype('f')
def projection(scene,index):
 world=frame(index)
 u=np.arange(NX,dtype='f')+.5;v=np.arange(NY,dtype='f')+.5
 data=np.empty((NY,NX,2),'f')
 for i in range(0,NY,96):
  sl=slice(i,i+96)
  d,y=world(*np.meshgrid(u,v[sl]))
  q=positions(d,y);vis,dep=sunlight(scene,q)
  data[sl,:,0]=vis.reshape(-1,NX)
  data[sl,:,1]=dep.reshape(-1,NX)
 near=cv2.GaussianBlur(data[:,:,0],(0,0),1.288,sigmaY=1.04)
 far=cv2.GaussianBlur(data[:,:,0],(0,0),4.37,sigmaY=3.07)
 depth=cv2.GaussianBlur(cv2.dilate(data[:,:,1],np.ones((5,5),'B')),(0,0),3.)
 shade=near+(far-near)*np.clip(depth*.086,0.,1.)
 ao=np.empty((NY//4,NX//4),'f')
 u0=u.reshape(-1,4).mean(1);v0=v.reshape(-1,4).mean(1)
 for i in range(0,len(v0),124):
  sl=slice(i,i+124)
  q=positions(*world(*np.meshgrid(u0,v0[sl])))
  ao[sl]=ambient(scene,q,22).reshape(-1,NX//4)
 ao=cv2.resize(cv2.GaussianBlur(ao,(0,0),.593),(NX,NY),interpolation=cv2.INTER_CUBIC)
 return np.clip(np.rint(np.dstack([shade,ao])*255),0,255).astype('B')
def brick():
 raw=(ASSET/'n2_footbrick.vtf').read_bytes()
 return np.frombuffer(raw[-512*512*3:],'B').reshape(512,512,3)
def albedo(index):
 grid=frame(index)
 pic=np.empty((NY,NX,3),'B');brickwork=brick()
 u=np.arange(NX,dtype='f')+.5;v=np.arange(NY,dtype='f')+.5
 rng=np.random.default_rng(215+index)
 for i in range(0,NY,160):
  sl=slice(i,i+160)
  d,y=grid(*np.meshgrid(u,v[sl]));z,touch=geometry(d,y)
  x=(d+b.road(y).astype('f'))*.61
  t=y*.611
  a=rng.standard_normal(d.shape,dtype='f')
  def surf(k,step):return terrain2.region(None,x,t,k,step).astype('f')
  moss=surf('Grass',2.619);grain=surf('Road',3.15)
  road=grain*.53+(surf('Road',5.55)*.31+25.)
  slab=surf('Paver',4.74)*.74+np.array([59.,55.,46.],'f')
  earth=moss*.553+[42.,25.,10.]+a[:,:,None]*5.
  earth+=np.sin(x*18.4+t*12.7)[:,:,None]*5.
  block=earth.copy()
  # Brushed fieldstone at both waterlines. Discreet expansion joints.
  curb=(d<5.409)|((d>=10.252)&(d<10.493))|((d>=b.WATER_A-.432)&(d<b.WATER_B+.456))|((d>=23.148)&(d<23.359))
  block[curb]=slab[curb]*.85
  block[curb&((y%1.39)<.062)]*=.64
  block[d>23.359]=road[d>23.359]
  pave=(d>=6.618)&(d<10.252)
  # remap converts look-ups to signed 16-bit internally. Wrap before
  # conversion, so the northern strips retain their mortar courses.
  brick_u=((d-6.618)*.317%1.)*512.
  brick_v=((-t*.516)%1.)*512.
  tile=cv2.remap(brickwork,brick_u,brick_v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
  assert np.mean(np.abs(np.diff(tile[:,(d[0]>7.1)&(d[0]<9.8)].astype('f'),axis=0)))>2.5
  wear=np.clip((abs(d-8.446)-1.264)*2.973,0.,.44)
  block[pave]=tile[pave]*1.043+8.
  cover=(wear*(.92+.16*np.sin(t*2.226+x*4.634+np.sin(x*19.22))))[pave,None]
  block[pave]+=(earth[pave]*.763-block[pave])*cover
  # Small dry leaves caught in the edges of the path, integrated in the
  # shading sample rather than a stack of coplanar decal meshes.
  leaf=(a>2.219)&(abs(d-8.476)>1.304)&(d<12.776)&(d>5.61)
  block[leaf]=np.array([158.,112.,54.])+a[leaf,None]*np.array([17.,12.,6.])
  for c in b.CROSS:
   dist=np.abs(y-c)
   hit=dist<b.half(c)
   if not hit.any():continue
   block[hit]=slab[hit]*[1.017,.987,.973]
   # Gray centre deck and light raised sidewalks.
   if c in b.AVENUES:
    raised=hit&(dist>=b.HALF-b.WALK)
    block[raised]=slab[raised]*1.099
    block[hit&(np.abs(dist-(b.HALF-b.WALK))<.083)]=[110,106,99]
   grout=hit&(((d+.428)%1.507<.041)|((y-c+.027)%1.206<.041))
   block[grout]*=.849
   joint=hit&((abs(d-6.32)<.053)|(abs(d-25.679)<.053))
   block[joint]*=.676
   # Cast circular service cover just beyond the eastern bridge joint.
   if c in b.AVENUES:
    r=(d-26.584)**2+(y-c+.71)**2
    block[r<.338]=[79,80,78];block[r<.262]=[135.,132.,122.]
    block[(r<.211)&(((d+y)%.162)<.066)]*=.831
  pic[sl]=np.clip(block+a[:,:,None]*3.1,0,255).astype('B')
 return pic
def bake():
 scene=None
 for j in range(len(BREAKS)-1):
  path=TMP/f'banklight{j}.npy'
  if not path.is_file()or '--force'in sys.argv:
   if scene is None:scene=Scene()
   field=projection(scene,j)
   np.save(path,field)
  else:field=np.load(path)
  out=tint(albedo(j),field,sky=(.67,.734,.812),sun=(1.083,1.051,1.015),ao=.518)
  name=f'n2_bankday{j}'
  Image.fromarray(out).save(PREVIEW/(name+'.jpg'),quality=96)
  dest=ASSET if '--install'in sys.argv else PREVIEW
  vtf(dest/name,out,clamp=True)
  vmt(dest/name,'UnlitGeneric',{'$basetexture':'nau/'+name,'$model':1,'$nocull':1,'$surfaceprop':'concrete'})
  print(name,field.mean((0,1)),years(),flush=True)
if __name__=='__main__':bake()
