"""Build disposable Cycles texture mip levels for small-memory machines.
Keeps all original 2K/4K colour and linear data at their original paths.
"""
import sys,os
from pathlib import Path
import cv2,numpy as np
cv2.setNumThreads(2)
ROOT=Path(__file__).resolve().parent.parent
work=Path(os.environ.get('NAU_WORK',ROOT.parent/'NAU_Work'))/'render_mip'
def make(m):
 d=work/str(m);d.mkdir(exist_ok=True,parents=True)
 count=0
 for f in sorted((ROOT/'Textures').glob('*/*.png')):
  dst=d/f.relative_to(ROOT/'Textures')
  if dst.is_file()and dst.stat().st_mtime>f.stat().st_mtime:continue
  im=cv2.imread(str(f),-1)
  if im is None or min(im.shape[:2])<=m:continue
  dst.parent.mkdir(exist_ok=True)
  w=m
  if f.name.endswith('_BaseColor.png') and f.parent.name in {'Deyi','Paver','OldGranite','Bark','Road','Concrete','College','Arena','Refec','Granite','Academy','Grass'}:w=min(2048,w*2)
  if f.name.endswith(('_NormalGL.png','_BaseColor.png')) and f.parent.name in {'Deyi','Paver','OldGranite','Bark','Road'}:w=min(2048,w*2)
  side=max(im.shape[:2])
  if w>=side: continue
  x=cv2.resize(im,(round(im.shape[1]*w/side),round(im.shape[0]*w/side)),interpolation=cv2.INTER_AREA)
  if f.name.endswith('_NormalGL.png'):
   n=x.astype('f')-127.5
   x=np.clip(n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),.01)*127.5+128.,0,255).astype('B')
  assert cv2.imwrite(str(dst),x,[cv2.IMWRITE_PNG_COMPRESSION,1])
  count+=1
 print('Mips',count,d)
if __name__=='__main__':make(int(sys.argv[1]) if len(sys.argv)>1 else 1024)

