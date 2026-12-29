"""A soft roll-off for lit paint, porcelain, paper and aluminum. Leave
the palette rows used for illuminated signs and emission unchanged."""
from cfg import *
from model_materials import RGB,SLOTS
from kit import EMISSIVE
def build(install=False):
 u=np.linspace(.19,1.41,256).reshape((1,256,1))
 values=RGB[:,None,:]*u
 brightness=values.max(axis=2,keepdims=True)
 out=values.copy()
 matte=set('DeskWhite Porcelain DeskIvory LightWall DeskWall Paper Book10 Snow Headcase Canvas RockWhite DeskCharcoal ChromeKey ChairCream'.split())
 saturation=set('EventRed RedSeat VinylRed ClothRed RoseLinen SportsRed'.split())
 count=0
 for i,k in enumerate(KEYS):
  if k in EMISSIVE or k.startswith('Zz') or k.endswith(('LED','Lamp','Line','Light','Sign','Glow','LEDCar')):continue
  if k in matte:th,hi=157.,(213. if k=='DeskWhite' else 222.)
  elif k in saturation:th,hi=166.,236.
  elif RGB[i].min()>166:th,hi=187.,229.
  else:continue
  # Scale RGB together to preserve the chromaticity under sunlight.
  excess=np.maximum(0.,brightness[i]-th)
  adjusted=np.minimum(th,brightness[i])+(hi-th)*(-np.expm1(-excess/(hi-th)))
  out[i]*=adjusted/np.maximum(brightness[i],.05)
  count+=1
 data=np.zeros((SLOTS,256,3),'B')
 data[:len(KEYS)]=np.clip(out,0,255)
 pic=np.repeat(data,2,axis=0)
 path=TMP/'rolloff'
 path.mkdir(exist_ok=True)
 vtf(path/'ramp',pic,compression=False,clamp=True,mip=False)
 a=path/'ramp.vtf'
 b=ASSET/a.name
 assert a.stat().st_size==b.stat().st_size and a.read_bytes()[:32]==b.read_bytes()[:32]
 for k in EMISSIVE:
  if k in KEYS:
   j=KEYS.index(k);assert np.all(np.clip(values[j],0,255).astype('B')==data[j])
 print('Tone palette',count,'of',len(KEYS),'rows')
 for k in ['DeskWhite','Book10','Snow','RockWhite','VinylRed','WhiteLED']:
  j=KEYS.index(k)
  print(k,RGB[j].tolist(),data[j][[169,209,251]].tolist())
 if install:shutil.copy2(a,b)
if __name__=='__main__':build('--install'in sys.argv)
