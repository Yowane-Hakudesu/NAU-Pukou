"""Runze Square. Sunlit timber, screen-printed flag faces and painted metal."""
from daylight import Sun,SUN,intensity
from model_materials import *
C=2**-.5
x0,y0,rx,ry=-15.84,-194.7,31.68,17.7
def project(T):
 x=(T[:,:,0]+T[:,:,1])*C-3.25
 y=(T[:,:,1]-T[:,:,0])*C
 return np.stack(((x-x0)/rx,(y-y0)/ry),-1)
def fabric():
 color_ramps()
 # UVs cover the whole cloth rather than just the seal. The front and 
 # reverse have independent directional lighting, but share the artwork.
 W,H=2048,1024
 for ink,name in [('ZzRed','seal_red'),('ZzBlue','seal_blue')]:
  red=ink=='ZzRed'
  sz=1.288 if red else 1.242
  photo=np.asarray(Image.open(ROOT/'Textures'/'Seals'/(ink+'.jpg')).convert('RGB'),'B')
  for reverse in [False,True]:
   cloth=np.empty((H,W,3),'B')
   for j in range(0,H,64):
    s,t=np.meshgrid((np.arange(W,dtype='f')+.5)/W,(np.arange(j,j+64,dtype='f')+.5)/H)
    uu=(s-.5)*2.65/sz;vv=(t-.5)*1.77/sz
    x,y=(.489+.692*uu,.466+.692*vv) if red else (.5+uu,.5+vv)
    dye=cv2.remap(photo,x*photo.shape[1]-.5,y*photo.shape[0]-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(255,255,255))
    dye[np.maximum(np.abs(uu),np.abs(vv))>.5]=255
    a=s if reverse else 1.-s
    phase=(-1 if red else 1)*.612
    # Derivative of the same wavy cut used in homecoming.py. Silk transmits
    # warm sunlight through the reverse. Weave stays much finer than a fold.
    der=(.68*a+.32*np.sqrt(a))*(1.294*np.cos(8.87*a+.91*t+phase)+.802*np.cos(16.7*a-1.6*t)-.406*np.sin(29*a+2.746*t))/2.65
    weave=.009*np.cos(s*1633.*np.pi)*np.cos(t*943.*np.pi)+.006*np.sin(t*813.*np.pi)
    mult=(.70+.154*der if reverse else .762-.199*der)+weave-.076*np.exp(-a*26.)
    mult+=.041*np.sin(a*8.87+t*.91+phase)
    hem=np.minimum(np.minimum(t,1-t)*1.77,np.minimum(s,1.-s)*2.65)
    mult-=.089*np.exp(-((hem-.022)/.0028)**2)
    cloth[j:j+64]=np.clip(dye*mult[:,:,None]*[.993,1.,1.009],0,223).astype('B')
   target=name+('_back' if reverse else '')
   vtf(TEXTURES/target,cloth,False,True)
   vmt(TEXTURES/target,'UnlitGeneric',{'$basetexture':'nau/'+target,'$nocull':0,'$model':1,'$surfaceprop':'cloth'})
def timber():
 light=Sun(World(),trees=False)
 w,h=4096,2048
 data=np.empty((h,w,3),'B')
 grain=np.asarray(pbrbase('Deck').resize((1024,1024),Image.Resampling.LANCZOS),'f')
 cv2.setNumThreads(1)
 # A continuous lightfield covers the entire staggered deck; grain and
 # weathering, on the other hand, change from board to board.
 for j in range(0,h,32):
  X,Y=np.meshgrid(x0+rx*(np.arange(w,dtype='f')+.5)/w,y0+ry*(1-(np.arange(j,j+32,dtype='f')+.5)/h))
  layer=np.floor((Y+194.544)*117./17.237)
  board=np.floor((X+15.528+4.996-1.863-(layer%4)*.918)/4.996)
  v=(layer*129.31+board*73.52)%1024.
  wood=cv2.remap(grain,(Y*294.1+v)%1024,(X*211.+v*2.1)%1024,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
  wood=(wood*.78+wood.mean(axis=2,keepdims=True)*.22)*[.925,1.052,1.172]+[6,9,12]
  q=np.stack(((X+3.25-Y)*C,(X+3.25+Y)*C,np.full_like(X,1.281)),2).reshape(-1,3)
  n=np.zeros_like(q);n[:,2]=1.
  vis=light.disk(q,n,steps=4)
  ao=light.ambient(q,n,10,4.6)
  warm=intensity(ao,vis,n[:,2],SUN[2]).reshape(32,w)
  warm*=(.96+.034*np.sin(v*.193))
  a=wood*warm[:,:,None]
  data[j:j+32]=np.clip(a,0,255).astype('B')
  if j%512==0:print('Pier',j,flush=True)
 flat('pier_wood',data,'wood',True)
def paving_uv(T):
 x=(T[:,:,0]+T[:,:,1])*C-3.25
 y=(T[:,:,1]-T[:,:,0])*C
 return np.stack((.5+x/83.4,.5+(y+232.18)/76.2),-1)
def sun_rock(light):
 from karst import DX,DY,NU,NV,strip
 from daylight import normalize,rowsum
 tile=np.asarray(pbrbase('ZzYan'),'f')
 nrm=np.asarray(Image.open(ROOT/'Textures/ZzYan/ZzYan_NormalGL.png'),'f')/127.5-1
 cv2.setNumThreads(1)
 w,h=1024,512
 data=np.empty((h*4,w*4,3),'B')
 for i in range(16):
  pos=strip(i).astype('f')
  X,Y,Z=pos.transpose(2,0,1)
  pos=np.stack(((X+3.25-Y)*C,(X+3.25+Y)*C,Z),-1)
  norm=normalize(np.cross(np.roll(pos,-1,axis=1)-np.roll(pos,1,axis=1),np.gradient(pos,axis=0)))
  full=np.concatenate((pos,pos[:,:1]),axis=1)
  norms=np.concatenate((norm,norm[:,:1]),axis=1)
  for j in range(0,h,96):
   u,v=np.meshgrid((np.arange(w,dtype='f')+.5)/w,1.-(np.arange(j,min(h,j+96),dtype='f')+.5)/h)
   s,t=np.clip((u-.004)/.992,0,1)*NU,np.clip((v-.008)/.984,.008,.992)*NV
   def sample(table):return cv2.remap(table,s,t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3)
   p=sample(full)
   n=normalize(sample(norms))
   q=p+n*.023
   occ=light.ambient(q,n,14,3.7)
   e=light.disk(q,n,2)
   s=u*DX*(len(tile)/2.56)
   t=(4-v-i//4)*DY*(len(tile)/2.56)
   def grain(a):return cv2.remap(a,s,t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).reshape(-1,3)
   shade=np.maximum(0,n@SUN+.37*grain(nrm)[:,0])
   f=intensity(occ,e,n[:,2],shade)
   f*=np.clip(.761+.12*(p[:,2]-1.36)+.082*occ,.671,1.065)
   result=grain(tile)*f[:,None]
   x=i%4*w;y=(3-i//4)*h+j
   data[y:y+t.shape[0],x:x+w]=np.clip(result,0,249).astype('B').reshape(-1,w,3)
  if i%4==3:print('Karst',i+1,flush=True)
 flat('taihu',data,'rock',True)
def paving(light):
 cv2.setNumThreads(1)
 # The central approach and the two small lawn paths are coplanar. Bake the
 # backing slab once, including the silhouette of the lettering and shrubs.
 w=4096
 data=np.empty((w,w,3),'B')
 tile=np.asarray(pbrbase('Paver').resize((512,512),Image.Resampling.LANCZOS),'f')
 for j in range(0,w,32):
  X,Y=np.meshgrid(((np.arange(w,dtype='f')+.5)/w-.5)*83.4,(.5-(np.arange(j,j+32,dtype='f')+.5)/w)*76.2-232.18)
  q=np.stack(((X+3.25-Y)*C,(X+3.25+Y)*C,np.full_like(X,1.212)),2).reshape(-1,3)
  n=np.zeros_like(q);n[:,2]=1.
  vis=light.disk(q,n,steps=2)
  lo=q.reshape(32,w,3)[::4,::4].reshape(-1,3)
  ao=cv2.resize(light.ambient(lo,n[:len(lo)],20,6.8).reshape(8,w//4),(w,32),interpolation=cv2.INTER_LINEAR).ravel()
  f=intensity(ao,vis,n[:,2],SUN[2]).reshape(X.shape)
  stone=cv2.remap(tile,X*512/4.8,-Y*512/4.8,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
  data[j:j+32]=np.clip(stone*(f*.961)[:,:,None],0,243).astype('B')
  if j%1024==0:print('Paving',j,flush=True)
 flat('plaza_slab',data,'concrete',True)
if __name__=='__main__':
 init()
 fabric()
 if '--fast' not in sys.argv:
  if '--stone' not in sys.argv:timber()
  lighting=Sun(World())
  sun_rock(lighting)
  paving(lighting)

