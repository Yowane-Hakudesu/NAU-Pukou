"""Prepare glass, stone, exposed pavement and trim for the independent Source map.
Repack the in-engine ENU captures into the DirectX cubemap face convention.
"""
from texel_sun import *
from hydro import vtf_stream
ZONES=[(50,-46),(-50,48),(91,105),(328,21),(-301,162),(123,339),(501,173),(-200,456)]
PANE=np.array([k in GLAZED or k in ['ArenaWin','GymGlass','GlazeAtrium'] for k in KEYS])
TRUEUV=np.array([k in ['RoomGrey','RoomPale','RoomBlue','RoomDark','RoomWarm','Glass','Window','CityWindow']for k in KEYS])
def env_cube(captures,index,target,side=256,blur=.0):
 # Convert views at yaw 0,180,90,270 and pitch -90,+90 to D3D
 # (+X,-X,+Y,-Y,+Z,-Z,sphere). Always stay in the scene's native Z-up frame.
 images=[]
 for i in range(6):
  path=captures/f'r{index}_{i}.jpg'
  data=cv2.imread(str(path))
  assert data is not None and data.shape[0]==data.shape[1],path
  img=cv2.resize(data,(side,side),interpolation=cv2.INTER_AREA)[:,:,::-1]
  if i==1:img=img[::-1,::-1].transpose(1,0,2)
  elif i==2:img=img[::-1]
  elif i==3:img=img[:,::-1]
  else:img=img.transpose(1,0,2)
  if blur:img=cv2.GaussianBlur(img,(0,0),blur)
  images.append(np.ascontiguousarray(img))
 vtf_stream(TEXTURES/target,[*images,images[4]],True)
def glass(capture):
 room=cv2.imread(str(ROOT/'Textures'/'Glass'/'Opening_LightData_2K.png')).astype('f')/255.
 reflect,lights,luma=room.transpose(2,0,1)
 # Preserve the modeled dimensions of the openings, roller shades, shelves
 # and the edges of glass panels behind the outer solar reflection.
 base=np.array([13.,18.,22.],'f')+luma[:,:,None]*np.array([57.,61.,63.],'f')+reflect[:,:,None]*np.array([18.,34.,45.],'f')
 base+=lights[:,:,None]*np.array([42,41,27],'f')
 vtf(TEXTURES/'day_rooms',base.clip(1,173).astype('B'))
 vtf(TEXTURES/'day_panes',np.clip(np.repeat((191.+reflect[:,:,None]*58.),3,axis=-1),0,255).astype('B'))
 vtf(TEXTURES/'day_blue',np.full((32,32,3),[33,46,58],'B'))
 vtf(TEXTURES/'day_tower',np.full((32,32,3),[54,73,85],'B'))
 for j in range(len(ZONES)):
  if capture:env_cube(DEV/('qa'+capture),2 if capture=='pressProbe' and j==1 else j,'scene_'+str(j),256,.82)
  for m in ['rooms','blue','tower']:
   opts={'$basetexture':'nau/day_'+m,'$nocull':1,'$model':1,'$surfaceprop':'glass',
    '$envmap':'nau/scene_'+str(j),'$envmaptint':'[.076 .092 .111]' if m=='rooms' else '[.032 .046 .061]' if m=='blue' else '[.054 .071 .09]',
    '$envmapsaturation':'[.74 .79 .85]'}
   if m=='rooms':opts['$envmapmask']='nau/day_panes'
   vmt(TEXTURES/(m+str(j)),'UnlitGeneric',opts)
def daylight_kit():
 # Tile families for geometry too small for a full architectural print.
 # Unify the stone even on tiny sliver triangles along complex outlines.
 for name,source,tint,scale,surf in [
   ('stone_face','OldGranite',(1.21,1.19,1.16),2048,'rock'),
   ('stone_rough','Portal',(.871,.894,.905),1024,'rock'),
   ('pedestal','Granite',(1.22,1.24,1.26),1024,'rock'),
   ('lawn','Grass',(1.31,1.34,1.17),2048,'grass'),
   ('step_light','Paver',(1.24,1.22,1.15),2048,'concrete'),
   ('step_dark','Paver',(.774,.798,.848),1024,'concrete'),
   ('neutral','MusicStone',(1.141,1.13,1.124),1024,'concrete'),
   ('roof_dark','Slate',(.811,.89,1.04),1024,'metal')]:
  tex=np.asarray(pbrbase(source).resize((scale,scale),Image.Resampling.LANCZOS),'f')
  color=tex*np.array(tint,'f')
  if name=='stone_face':color=np.minimum(216.,color)
  flat(name,np.clip(color,0,246).astype('B'),surf,detail=True)
# Nominal tile size in metres, names ordered darkest edge to sun-facing cap.
INLAYS={'Mosaic':('celadon',2.4,'tile'),'WetSlate':('mooring',4.8,'concrete'),'MossPaver':('mossbrick',3.2,'brick')}
def wet_inlays():
 for k,(key,step,surf) in INLAYS.items():
  base,nor,orm=surface(k,1024)
  # Hand-finished paving, exposed cut edges and glazed tile. Albedo, AO,
  # micro-slope and specular mask are sampled in metres in the same UV frame.
  x,y,z=(nor.astype('f')/127.5-1.).transpose(2,0,1)
  ao,rough,_=(orm.astype('f')/255.).transpose(2,0,1)
  facing=np.clip(x*.697-y*.238+z*.677,-.34,1.)
  radiance=(.622+ao*.378)*(.965+.365*(facing-.61))
  glint={}
  if k!='MossPaver':
   gloss=np.clip((1.-rough)**1.7*ao,.0,1.)
   mask=key+'_spec'
   vtf(TEXTURES/mask,np.repeat((gloss*255.).astype('B')[:,:,None],3,axis=2))
   glint={'$envmap':'nau/scene_7','$envmapmask':'nau/'+mask,'$envmaptint':'[.021 .031 .042]' if k=='WetSlate' else '[.027 .035 .04]'}
  for i,(power,fill) in enumerate([(.61,[.919,.96,1.038]),(.845,[.957,.982,1.012]),(1.096,[1.013,.998,.957])]):
   v=base*radiance[:,:,None]*power*np.array(fill,'f')
   if k=='Mosaic':v*=np.array([.881,.926,.949],'f')
   flat(key+str(i),np.clip(v,3.,232.).astype('B'),surf,detail=True,extra=glint)
def names():
 return [key+str(j)for key,_,_ in INLAYS.values() for j in range(3)]+[chartname(i) for i in range(48)]+[m+str(i)for m in ['rooms','blue','tower']for i in range(len(ZONES))]+['stone_face','stone_rough','pedestal','lawn','step_light','step_dark','neutral','roof_dark']
def init_names():
 if 'sun_00'not in NAMES:
  from ponds import stylename
  from court_finish import names as trim
  NAMES.extend(list(trim)+names()+[stylename(i)for i in range(1,27)]+['seal_blue','seal_red','seal_red_back','seal_blue_back','pier_wood','taihu','plaza_slab'])
def assign(ident,ok,T,K,U,n,A,kind,UV,M,ds):
 init_names()
 center=T.mean(axis=1)
 if ds is not None:
  d,a=ds[0][ok],ds[1][ok]
  direct=np.maximum(.0,n@SUN)
  factor=intensity(a,d,n[:,2:3],direct[:,None])
  # Medium occlusion stays legible at the scale of the Source camera.
  factor[LIT[K]]=np.maximum(factor[LIT[K]],.919)
  use=M==0
  UV[use]=ramp_uv(K[use],factor[use])
  grouped=(M>=5)&(M<26)
  M[grouped]=5+3*WGROUP[K[grouped]]+np.digitize(factor[grouped].mean(1),[.686,.947])
  strength=factor.mean(1)
 else:strength=np.ones(len(K),'f')
 if kind in ['street','shell']:
  # Fill alternate small triangles of triangulated letter-stone, parterre and
  # road meshes from continuous physical coordinates.
  for family,keyname,meter in [('OldGranite','stone_face',7.2),('Grass','lawn',8.7),('MusicStone','neutral',5.5),('Boulder','stone_rough',4.8),('Paver','step_light',4.8),('Granite','pedestal',6.)]:
   b=K==KEYS.index(family)
   if not b.any():continue
   if family in ['Paver','Granite']:b&=(A>.026)
   if family=='Grass':
    UV[b,:,0]=(T[b,:,0]+1152.)/meter
    UV[b,:,1]=(T[b,:,1]-1152.)/meter
   elif family=='Boulder':
    UV[b,:,0]=(T[b,:,0]+T[b,:,1])*(.7071/meter)
    UV[b,:,1]=(T[b,:,2]+.168*T[b,:,1])/meter
   else:UV[b]=U[b]/meter
   M[b]=NAMES.index(keyname)
   if family=='Paver':M[b&(strength<.899)]=NAMES.index('step_dark')
  glaze=np.flatnonzero(PANE[K])
  if len(glaze):
   e=center[glaze,:2]
   zone=np.sum((e[:,None,:]-np.array(ZONES,'f')[None,:,:])**2,axis=2).argmin(1)
   room=TRUEUV[K[glaze]]&(np.abs(U[glaze]).max((1,2))<=1.005)&(np.ptp(U[glaze],axis=1).max(1)<.184)
   sky=np.isin(K[glaze],[KEYS.index(k) for k in ('GlazeAtrium','Skyglass','Skyglass2')])
   M[glaze]=zone+np.where(room,NAMES.index('rooms0'),np.where(sky,NAMES.index('tower0'),NAMES.index('blue0')))
   UV[glaze]=U[glaze]
  if ident:apply(ident,UV,M,ok,NAMES)
  # Clamp light paint to its diffuse shoulder and keep a slight cool fill
  # inside the guard and on the shaded edges of the extruded letters.
  white=K==KEYS.index('ZzWhite')
  if white.any():
   nw=n[white]
   f=np.clip(factor[white],.27,1.24)
   light=.206+.477*f+.041*nw[:,2:3]+.044*(nw@SUN)[:,None]
   cable=(np.ptp(T[white],axis=1).max(1)>1.22)&(A[white]<.127)
   light[cable]=.737+.094*nw[cable,2:3]+.038*(nw[cable]@SUN)[:,None]
   UV[white]=ramp_uv(K[white],np.clip(light,.469,.849))
   M[white]=0
  for label,level,contrast in [('ZzInk',.845,.116),('ZzLove',.826,.218),('Flag',.848,.228),('PetalGold',.856,.136)]:
   active=K==KEYS.index(label)
   if label in ['Flag','PetalGold']:active&=(center[:,2]>12)&(center[:,0]>184.)&(center[:,1]<-176.)
   if not active.any():continue
   if label in ['Flag','PetalGold']:
    # Two faces of one sheet of fabric. Stars have diffuse transmission.
    raw=(n[active]@SUN)[:,None]
    levels=level+contrast*(np.abs(raw)-.59)+np.zeros((1,3),'f')
   else:levels=level+contrast*(factor[active]-1.)
   M[active]=0
   UV[active]=ramp_uv(K[active],levels)
  silk=K==KEYS.index('ZzSilk')
  for pigment,surface in [('ZzBlue','seal_blue'),('ZzRed','seal_red')]:
   red=pigment=='ZzRed'
   side=((center[:,0]+center[:,1])*.70710678-3.25)<0
   select=(K==KEYS.index(pigment))|(silk&(side==red))
   if not select.any():continue
   reverse=select&(n[:,0]<n[:,1])
   M[select]=NAMES.index(surface)
   M[reverse]=NAMES.index(surface+'_back')
   base=(.489,.534)if red else(.5,.5)
   sz=1.288/.692 if red else 1.242
   UV[select]=.5+(U[select]-base)*sz/np.array([2.65,1.77])
   # Source uses CW for the visible side; pipeline.smd already flips the
   # ordinary double-sided solids. Keep the two prints facing outward.
   UV[select]=UV[select,::-1]
   T[select]=T[select,::-1]
  deck=(K==KEYS.index('Deck'))&(np.abs(center[:,2]-1.276)<.002)&(n[:,2]>.99)
  if deck.any():
   from plaza import project
   rect=project(T[deck])
   ids=np.flatnonzero(deck)[np.all((rect>=0)&(rect<=1.),axis=(1,2))]
   M[ids]=NAMES.index('pier_wood')
   UV[ids]=project(T[ids])
  karst=K==KEYS.index('ZzYan')
  if karst.any():
   from karst import DX,DY
   M[karst]=NAMES.index('taihu')
   UV[karst]=U[karst]/np.array([DX*4,DY*4],'f')
  runze=(K==KEYS.index('Paver'))&(np.abs(center[:,2]-1.204)<.002)&(n[:,2]>.99)&(A>1200.)
  if runze.any():
   from plaza import paving_uv
   rect=paving_uv(T[runze])
   ids=np.flatnonzero(runze)[np.all((rect>=0)&(rect<=1.),axis=(1,2))]
   M[ids]=NAMES.index('plaza_slab')
   UV[ids]=paving_uv(T[ids])
  for k,(name,step,surf) in INLAYS.items():
   pane=K==KEYS.index(k)
   if not pane.any():continue
   ids=np.flatnonzero(pane)
   UV[ids]=U[ids]/step
   # Horizontal disks share a continuous tile grid across their triangle fans.
   mat=np.abs(n[ids,2])>.992
   h=ids[mat]
   UV[h]=T[h,:,:2]/step
   tonal=np.where(mat,np.maximum(.805,strength[ids]),np.minimum(.967,strength[ids]))
   M[ids]=NAMES.index(name+'0')+np.digitize(tonal,[.684,.935])
  from court_finish import project as spotlight
  spotlight(T,K,n,UV,M)
  if WET[K].any():
   from ponds import classify
   classify(T,K,n,UV,M,NAMES)
 return UV,M
if __name__=='__main__':
 init()
 if '--kit'in sys.argv:daylight_kit()
 if '--inlay' in sys.argv or '--kit'in sys.argv:wet_inlays()
 capture=next((s for s in sys.argv if s.startswith('press')),None)
 glass(capture)

