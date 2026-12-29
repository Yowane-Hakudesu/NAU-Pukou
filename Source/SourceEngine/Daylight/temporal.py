"""Check temporal drift on flat surface regions in untouched client frames."""
import sys,cv2,numpy as np,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
cv2.setNumThreads(1)
ROIS={
 'road0':[(.06,.62),(.5,.58),(.95,.69),(.94,.92),(.05,.91)],
 'shade0':[(.06,.514),(.537,.438),(.94,.68),(.91,.927),(.07,.922)],
 'field':[(.283,.533),(.629,.525),(.868,.681),(.272,.691)],
 'jx_street':[(.293,.71),(.465,.584),(.631,.58),(.943,.919),(.276,.928)]}
def compare(a,b,key,static=False):
 def pic(p):
  v=cv2.imread(str(p),0)
  assert v is not None,p
  return v
 x,y=pic(a),pic(b)
 h,w=x.shape
 mask=np.zeros_like(x)
 cv2.fillPoly(mask,[np.rint(np.array(ROIS[key])*[w,h]).astype('i')],255)
 n=0
 if not static:
  s=cv2.goodFeaturesToTrack(x,maxCorners=780,qualityLevel=.004,minDistance=6,mask=mask)
  t,r,e=cv2.calcOpticalFlowPyrLK(x,y,s,None,winSize=(27,27),maxLevel=3)
  src=s[r[:,0]>0];dst=t[r[:,0]>0]
  H,keep=cv2.findHomography(src,dst,cv2.RANSAC,1.65)
  n=int(np.sum(keep))
  assert n>=12,(key,n)
  y=cv2.warpPerspective(y,H,(w,h),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR)
 def blur(x):
  return cv2.GaussianBlur(x.astype('f'),(5,5),.82) if not static else x.astype('f')
 d=np.abs(blur(x)-blur(y))[mask>0]
 return dict(pixels=len(d),align=n,mean=round(float(d.mean()),3),p95=round(float(np.percentile(d,95)),2),fraction_gt_22=round(float((d>22).mean()),6))
def run(name):
 f=HERE/('qa'+name)
 result={}
 for key in ROIS:
  for i in [1,2]:
   for st in [True,False]:
    other=key+'stat'+str(i)if st else ((key[:-1] if key.endswith('0')else key+'pan')+str(i))
    if not(f/(other+'.jpg')).exists():continue
    stats=compare(f/(key+'.jpg'),f/(other+'.jpg'),key,st)
    print(other,stats)
    result[other]=stats
 (f/'temporal.json').write_text(json.dumps(result,indent=2),encoding='ascii')
if __name__=='__main__':run(sys.argv[1])
