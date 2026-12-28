"""Source-optimized, day-lit outdoor materials and a 6-sided version of the CC0 sky."""
from terrain_uv import *
from valve_texture import *
# Small trim and distant foliage share a single light ramp. Large masonry
# surfaces keep their tileable PBR albedo in three baked sun exposures.
WALL_KEYS=['Deyi','Academy','Council','College','Refec','Arena','Granite','Paver','Concrete','Portal','RedTile','Slate','OldGranite','MusicStone','Deck','RoofZinc']
GLAZED=['Window','Glass','RoomBlue','RoomPale','RoomGrey','RoomWarm','RoomDark','CityWindow','CityGlass','GlassDark','Skyglass','Skyglass2','LobbyGold','GlassClear','CarGlass','CarScreen']
RAMP='ramp'
INK='ink'
AQUA='ripple'
RIPPLE='lake'
FOIL='twig'
WALL=['wall'+str(i) for i in range(7)]
SLOTS=512
def wallgroup(k):
 if k in ('Granite','Paver','Concrete','Deck','MusicStone'):return 3
 if k in ('OldGranite',):return 4
 if k in ('Slate','RedTile','RoofZinc'):return 5
 if k in ('Refec','College'):return 2
 if k in ('Deyi','Council'):return 0
 if k in ('Portal',):return 6
 return 1
WGROUP=np.array([wallgroup(k) if k in WALL_KEYS else -1 for k in KEYS])
SHINY=np.array([k in GLAZED for k in KEYS])
WET=np.array([k in WATER for k in KEYS])
LIT=np.array([k in ['ShopGlow','Lantern','PortalSign','GoldLetter','Flag','ColdLamp','Line','Marking','BlueSign','Frost','Display','Lamp','LightStone']for k in KEYS])
SCALE=np.array([SPEC[k]['metres'] if k in SPEC else 3.2 for k in KEYS],'f')
RGB=np.array([rgb(k) for k in KEYS],'f')
NAMES=[RAMP,INK,RIPPLE,AQUA,FOIL]+[k+str(t) for k in WALL for t in range(3)]+['canopy','crown_top','stem','regional','building_light','building_shade']
def flat(name,pic,surface='concrete',detail=False,version='',extra=None,alpha=False,no_mip=False):
 p=TEXTURES/name
 vtf(p,pic,compression=not no_mip and not alpha,clamp=no_mip,mip=not no_mip)
 opts={'$basetexture':'nau/'+name,'$nocull':1,'$model':1,'$surfaceprop':surface}
 if detail:
  opts.update({'$detail':'nau/grain','$detailscale':'2.5','$detailblendmode':0,'$detailblendfactor':'.214'})
 if extra:opts.update(extra)
 vmt(p,'UnlitGeneric',opts,proxies=version)
def color_ramps():
 # One slot of uniform height for each palette key. No vertical mip bleed.
 assert len(KEYS)<SLOTS
 table=np.zeros((SLOTS,256,3),'B')
 f=np.linspace(.19,1.41,256).reshape((1,256,1))
 table[:len(RGB)]=np.clip(RGB[:,None,:]*f,0,255)
 pic=np.repeat(table,2,axis=0)
 for k in [RAMP,INK,FOIL]:flat(k,pic,no_mip=True)
def setup_materials():
 color_ramps()
 # 7 masonry, stone and roofing families, each in 3 solar exposures.
 for j,k in enumerate(['Deyi','Academy','College','Granite','OldGranite','Slate','Portal']):
  img=np.asarray(pbrbase(k).resize((1024,1024),Image.Resampling.LANCZOS),'f')
  for q,fac in enumerate((.57,.792,1.03)):
   tint=np.array([1.015,.984,.936]) if q==2 else np.array([.943,.979,1.042])if q==0 else np.array([.992,1.,1.014])
   flat(WALL[j]+str(q),np.clip(img*fac*tint,0,255).astype('B'),detail=True)
 rng=np.random.default_rng(36)
 side=1024
 def field(h,w):
  noise=rng.normal(0.,1.,(h,w)).astype('f')
  X,Y=np.meshgrid(np.arange(side,dtype='f')*w/side,np.arange(side,dtype='f')*h/side)
  return cv2.remap(noise,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
 wave=.43*field(56,13)+.31*field(198,34)+.21*field(344,55)+.171*field(657,139)
 base=np.array([53.,92.,101.]) + wave[:,:,None]*np.array([12,16,19])
 glints=np.clip((wave-1.06)*.62,0,.56)[:,:,None]
 color=np.clip(base*(1.-glints)+np.array([194.,215.,233.])*glints,0,255).astype('B')
 proxies='''    "Proxies"
    {
        "TextureScroll"
        {
            "texturescrollvar" "$basetexturetransform"
            "texturescrollrate" "0.0075"
            "texturescrollangle" "65"
        }
    }
'''
 flat(RIPPLE,color,'water',version=proxies)
 flat(AQUA,np.clip(base*np.array([.73,.82,.73]),0,255).astype('B'),'water',version=proxies)
def ramp_uv(K,shade):
 U=np.empty((len(K),3,2),'f')
 U[:,:,0]=np.clip((shade-.19)/1.22,.009,.991)
 U[:,:,1]=1.-((K.astype('f')+.5)/SLOTS)[:,None]
 return U
def materialize(T,K,U,N,A,kind='shell',star=False):
 if kind=='sign':
  return ramp_uv(K,np.ones((len(K),3),'f')*.96),np.full(len(K),1,'i')
 # Pre-lighting only uses the mesh and light directions from the local model.
 normal=N[:,0] if N.ndim==3 else N
 vertical=normal[:,2]
 s=np.array([*D,1.]);s/=np.linalg.norm(s)
 dot=np.maximum(0.,(normal@s).astype('f'))
 factor=(.627+.079*vertical+.443*dot)
 if kind=='tree':
  f=np.repeat((.892+.14*vertical+.153*dot)[:,None],3,axis=1)
  return ramp_uv(K,f),np.full(len(K),4,'i')
 if kind=='kit':
  f=np.repeat((.889+.136*vertical)[:,None],3,axis=1)
 else:
  cen=T.mean(axis=1)
  # Inset sampling suppresses edge leaks on eaves.
  samples=T*.824+cen[:,None,:]*.176+normal[:,None,:]*.035
  cov=shadow_value(samples)
  f=factor[:,None]-(.127+dot[:,None]*.28)*cov
  f=np.maximum(.391,f)
  grey=SHINY[K]
  if grey.any():
   glass=.904+.215*np.clip((T[grey,:,2]-5.)/23.,-.17,1.)+.139*dot[grey,None]
   f[grey]=glass-.194*cov[grey]
  f[LIT[K]]=np.maximum(.86,f[LIT[K]])
 UV=ramp_uv(K,f)
 mat=np.zeros(len(T),'i')
 if kind in ('shell','street','kit'):
  groups=WGROUP[K];which=np.flatnonzero((groups>=0)&(A>.47)&(np.ptp(U,axis=1).sum(1)>.611))
  if len(which):
   bright=np.digitize(f[which].mean(1),[.704,.917])
   mat[which]=5+groups[which]*3+bright
   UV[which]=U[which]/SCALE[K[which],None,None]
  wet=WET[K]
  if wet.any():
   mat[wet]=np.where(K[wet]==KEYS.index('Water'),2,3)
   UV[wet]=T[wet,:,:2]/18.
 return UV,mat
def sky():
 hdr=cv2.imread(str(next((ROOT/'Textures'/'Sky').glob('*38d_partly*'))),-1)
 assert hdr is not None
 s=1024
 t=(np.arange(s,dtype='f')+.5)*(2/s)-1
 u,v=np.meshgrid(t,t)
 a=np.ones_like(u)
 # Calibrated against engine projections at yaw 0, 90, 180, 270 and zenith.
 views={'rt':(a,-u,-v),'lf':(-a,u,-v),'ft':(-u,-a,-v),'bk':(u,a,-v),'up':(v,-u,a),'dn':(-v,-u,-a)}
 for label,(x,y,z) in views.items():
  uu=((.5-np.arctan2(y,x)/(math.pi*2.)+.07547)%1)*hdr.shape[1]
  zz=z/np.sqrt(x*x+y*y+z*z)
  vv=(.5-np.arcsin(np.maximum(zz,.012))/math.pi)*hdr.shape[0]
  values=cv2.remap(hdr,uu-.5,vv-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[:,:,::-1]
  # Calibrate the angular cloud distribution against a brighter blue sky
  # and reserve a shoulder for HDR rather than flattening cloud whites.
  airmass=np.clip(zz,.0,1.)[:,:,None]
  blue=np.array([51.,118.,190.],'f')+np.exp(-airmass*3.85)*np.array([131.,92.,49.],'f')
  cloud=np.clip((values[:,:,:1]/np.maximum(.016,values[:,:,2:3])-.559)*2.41,.0,1.)
  cloud=cloud*cloud*(3.-2.*cloud)
  val=values[:,:,1:2]
  cloud*=.93
  c=blue*(.937+.097*np.clip((val-.12)*3.2,.0,1.))
  white=(.741+.247*np.clip((val-.21)*2.5,.0,1.))*np.array([237.,238.,239.],'f')
  pic=c*(1.-cloud)+white*cloud
  pic=pic+np.clip((val-.70)*.63,0.,1.)*(np.array([244.,242.,237.],'f')-pic)
  haze=np.clip((.127-airmass)*7.43,.0,1.)
  pic=np.clip(pic*(1.-haze)+np.array([174.,203.,222.])*haze,.0,243.).astype('B')
  name='nau_lao'+label
  p=GAME/'materials'/'skybox'/name
  vtf(p,pic,clamp=True,compression=False,mip=False)
  vmt(p,'UnlitGeneric',{'$basetexture':'skybox/'+name,'$ignorez':1,'$nofog':1,'$nomip':1,'$nolod':1})
if __name__=='__main__':init();setup_materials();sky()

