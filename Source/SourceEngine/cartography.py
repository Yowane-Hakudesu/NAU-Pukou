"""Top-down outdoor guide shared by the HUD and PC viewer.
Rasterise the model's own roofs and grounds. No airborne imagery is embedded.
"""
from terrain_uv import *
from vmf import NODRAW
from valve_texture import vtf,vmt
from pathlib import Path
import cv2,json
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2)
def color(hex):return tuple(bytes.fromhex(hex))
ROOF={'library':'C28242','class':'BB8262','admin':'AE876B','dorm':'BD9E76','food':'D78357','cultural':'BA815D','gate':'AD785A','sport':'B39071'}
def paint(size=2048):
 s=size/SIDE
 scene=World()
 z=np.full((size,size),-90.,'f');m=np.zeros_like(z,'u2')
 draw_grounds(z,m,LEFT,TOP,s)
 look=np.full((len(KEYS),3),color('DAD5BF'),'B')
 for v,c in [
  ('Clover Grass GrassDry','B9C8A0'),('Backdrop','D4D3B8'),('Shore','9CBAA5'),
  ('Pitch0 Pitch1','93B481'),('Track','D38A63'),('Line LineYellow','FDF1D5'),
  ('Road RoadGrey Marking','FCF6E5'),('CourtBlue CourtGreen','79AB9E'),('CourtRed','D59175'),('Tarmac Bench Edge','F4EACF'),
  ('Paver Concrete Granite MusicStone','F6ECDD')]:
  for k in v.split():look[KEYS.index(k)]=color(c)
 image=look[m].copy()
 # Analogous to an engraved relief. A single slope field avoids bogus drops on roofs.
 raw=np.fromfile(NAV/'Ground.r16',dtype='<u2').reshape(NWALK,NWALK)
 axis=(np.arange(size,dtype='f')+.5)/s
 xx,yy=np.meshgrid((LEFT+axis+1024)*2,(1024-TOP+axis)*2)
 heights=cv2.remap(raw,xx,yy,cv2.INTER_LINEAR).astype('f')*.001
 del raw,xx,yy
 relief=cv2.GaussianBlur(heights,(0,0),2.1)
 gy,gx=np.gradient(relief)
 brightness=np.clip((gx+gy)*86,-18,22)
 contour=cv2.morphologyEx(np.floor(relief/2.5).astype('B'),cv2.MORPH_GRADIENT,np.ones((2,2),'B'))
 nature=np.isin(m,[KEYS.index(k) for k in ('Grass','Clover','Backdrop','Shore')])
 brightness-=contour*6.
 image[nature]=np.clip(image[nature].astype('f')+brightness[nature,None],0,255)
 def xy(P):return np.rint((np.asarray(P)[:,:2]-[LEFT,TOP])*[s,-s]).astype('i')
 within=np.zeros_like(m,'B')
 cv2.fillPoly(within,[xy(scene.a.read('perimeter.json'))],1)
 rng=np.random.default_rng(172)
 for k,items in scene.ids.items():
  if k.startswith(('tree_','wood','ridge','crown','avenue','palm','willow','garden','taxodium','conifer')):
   p=np.array(items)
   for (i,j),h in zip(xy(p),p[:,5]):
    if not (0<=i<size and 0<=j<size and nature[j,i]):continue
    r=max(1,int(.38*s*h))
    tone=rng.integers(-9,12)
    cv2.circle(image,(i+1,j+2),r,(120,153,121),-1,cv2.LINE_AA)
    cv2.circle(image,(i,j),r,(int(142+tone),int(173+tone),int(130+tone)),-1,cv2.LINE_AA)
 for lake in scene.a.read('lakes.json'):
  line=xy(lake['shore'])
  cv2.fillPoly(image,[line],color('80B4B5'),cv2.LINE_AA)
  cv2.polylines(image,[line],True,color('619496'),2,cv2.LINE_AA)
 # Bridges are not lost beneath the large lake polygons.
 M=np.array(Image.open(NAV/'Surface.png'))
 xx,yy=np.meshgrid((LEFT+axis+1024)*2,(1024-TOP+axis)*2)
 mask=cv2.remap(M,xx,yy,cv2.INTER_NEAREST)
 del M,xx,yy
 image[mask==6]=color('FCF1D8')
 image[mask==5]=color('EBDEC3')
 # Exclude pavilion rooflights and hand-rails less than 2 m from the ground.
 heights-=16
 Z=np.full_like(z,-90.);groups=np.zeros_like(z,'u2')
 for o,T,K,U in scene.structural():
  group=o['group'].split('/')[0]
  if group not in ROOF:continue
  up=upward(T)
  T=T[up]
  if not len(T):continue
  draw(T,np.full(len(T),list(ROOF).index(group)+1,'u2'),Z,groups,LEFT,TOP,s)
 visible=Z>heights+2.37
 bmask=cv2.morphologyEx(visible.astype('B'),cv2.MORPH_CLOSE,np.ones((3,3),'B'))
 penumbra=np.roll(bmask,(5,4),(0,1))
 shadow=cv2.GaussianBlur(penumbra.astype('f'),(0,0),1.35)
 image=np.clip(image.astype('f')*(1.-.207*shadow[:,:,None]),0,255).astype('B')
 image[(bmask>0)&~visible]=color('BB956B')
 for ix,c in enumerate(ROOF.values()):
  image[(groups==ix+1)&visible]=color(c)
 edge=cv2.morphologyEx(bmask,cv2.MORPH_GRADIENT,np.ones((2,2),'B'))
 image[edge>0]=color('8A7259')
 # Areas outside the reference boundary fade into paper.
 alpha=cv2.GaussianBlur(within.astype('f'),(0,0),5.1)
 intensity=.62*(1.-alpha)
 image=np.clip(image*(1.-intensity[:,:,None])+np.float32([236.,230.,211.])*intensity[:,:,None],0,255).astype('B')
 pic=Image.fromarray(image)
 pic.save(NAV/'CampusMap.png')
 vtf(TEXTURES/'atlas',pic,clamp=True)
 vmt(TEXTURES/'atlas','UnlitGeneric',{'$basetexture':'nau/atlas','$nolod':1,'$vertexcolor':1,'$vertexalpha':1,'$ignorez':1})
 data=dict(local_bounds_m=[LEFT,TOP-SIDE,LEFT+SIDE,TOP],size=size,projection='ENU north-up, easting right',scale_m_per_pixel=1/s,legend={**ROOF,'lake':'80B4B5','road':'FCF6E5','runningtrack':'D38A63'})
 (NAV/'CampusMap.json').write_text(json.dumps(data,indent=1),encoding='utf8')
 print('Map',size,data['local_bounds_m'])
if __name__=='__main__':init();paint()

