"""Screen for unlit frames, ERROR textures and blown lights. Never rewrite captures."""
from pathlib import Path
import sys,cv2,json,numpy as np
from cfg import HERE,bc
cv2.setNumThreads(1)
def analyze(file):
 im=cv2.imread(str(file))
 if im is None or im.shape!=(1080,1920,3):return {'invalid':True}
 b,g,r=cv2.split(im[::4,::4])
 missing=(b>165)&(g<61)&(r>174)
 gray=cv2.cvtColor(im[::4,::4],cv2.COLOR_BGR2GRAY)
 return {k:round(float(n),7)for k,n in dict(checker=missing.mean(),black=(gray<5).mean(),blown=(gray>250).mean(),range95=np.percentile(gray,97.5)-np.percentile(gray,2.5)).items()}
def run(run):
 dest=HERE/('qa'+run)
 src=dest if (dest/'client.txt').is_file()else bc.GROOT/'garrysmod/data/nau_temp_check_1229'
 vals={f.stem:analyze(f)for f in sorted(src.glob('*.jpg'))}
 bad=[k for k,v in vals.items()if v.get('invalid')or v['black']>.725 or v['checker']>.0008 or v['blown']>.47 or v['range95']<8]
 print('Analyzed',len(vals),'frames; review',bad)
 for key in ['checker','black','blown']:
  print(key,sorted([(v[key],k)for k,v in vals.items()if key in v],reverse=True)[:4])
 if src==dest:
  (dest/'frames.json').write_text(json.dumps(dict(review=bad,frames=vals),indent=1),encoding='ascii')
if __name__=='__main__':run(sys.argv[1])
