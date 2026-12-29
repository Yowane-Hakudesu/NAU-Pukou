"""Three native animated flags. Texture UVs sample only the supplied clean seal."""
from cfg import *
from city import frame
ANCHOR=frame(374,np.array([300.73*math.sqrt(.5),-294.23*math.sqrt(.5),14.4]))
def fabric():
 original=PHOTOS/'没有右下角水印的校徽.png'
 photo=np.asarray(Image.open(original).convert('RGB'),'B')
 assert photo.shape[1]==549 and photo.shape[0]==475,photo.shape
 # UV domain of the supplied roundel. Centre and diameter are in source pixels.
 W,H=2048,1024
 for reverse in [False,True]:
  cloth=np.empty((H,W,3),'B')
  for j in range(0,H,64):
   s,t=np.meshgrid((np.arange(W,dtype='f')+.5)/W,(np.arange(j,j+64,dtype='f')+.5)/H)
   u=(s-.5)*2.65/1.256;v=(t-.5)*1.77/1.256
   dye=cv2.remap(photo,278.+u*466.,234.3+v*466.,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(255,255,255))
   a=s if reverse else 1.-s
   der=(.68*a+.32*np.sqrt(a))*(1.294*np.cos(8.87*a+.91*t+.612)+.802*np.cos(16.7*a-1.6*t)-.406*np.sin(29*a+2.746*t))/2.65
   weave=.009*np.cos(s*1633.*np.pi)*np.cos(t*943.*np.pi)+.006*np.sin(t*813.*np.pi)
   mult=(.70+.154*der if reverse else .762-.199*der)+weave-.076*np.exp(-a*26.)+.041*np.sin(a*8.87+t*.91+.612)
   hem=np.minimum(np.minimum(t,1-t)*1.77,np.minimum(s,1.-s)*2.65)
   mult-=.089*np.exp(-((hem-.022)/.0028)**2)
   cloth[j:j+64]=np.clip(dye*mult[:,:,None]*[.993,1.,1.009],0,223).astype('B')
  name='seal_blue'+('_back' if reverse else '')
  vtf(ASSET/name,cloth,False,True)
  vmt(ASSET/name,'UnlitGeneric',{'$basetexture':'nau/'+name,'$nocull':0,'$model':1,'$surfaceprop':'cloth'})
def build():
 name='runze_banners'
 # Rescale the rig's reference geometry and the translation keys equally.
 for which in ['','_loop']:
  path=(DEV/'smd'/(name+which+'.smd'))
  with (SMD/path.name).open('w')as f:
   for line in path.read_text().splitlines():
    e=line.split()
    if len(e)>=7 and e[0].isdigit() and not e[1].startswith('"'):
     e[1:4]=[f'{float(x)*M/16:.6f}'for x in e[1:4]]
     line=' '.join(e)
    print(line,file=f)
 qc=SMD/(name+'.qc')
 shutil.copy2(DEV/'smd'/qc.name,qc)
 bc.call('studiomdl',qc,cwd=SMD,log='compile_'+name)
 print('flags',ANCHOR,'ready')
def add(m):
 m.entity('prop_dynamic',ANCHOR,angles=f'0 {A:g} 0',model='models/nau/runze_banners.mdl',targetname='nau_runze_breeze',DefaultAnim='breeze',solid='0',disableshadows='1',disablebonefollowers='1',rendercolor='255 255 255',renderamt='255',mindxlevel='0',fademindist='-1',fademaxdist='0')
if __name__=='__main__':fabric();build()
