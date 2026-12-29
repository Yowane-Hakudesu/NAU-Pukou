"""World-space occluders inset into opaque architectural solids.
Use only large, vertical extrusions from the same collision sources. No
occluder spans a portal, glass panel, stair opening or transparent railing."""
from cfg import *
import pickle
def blocks():
 for tag in ('shell','academy','library','gymwing','gym','food','deyi','jingxiu','runyuan'):
  path=TMP/(tag+'_phys.bin')
  if not path.is_file():continue
  for k,v in pickle.loads(path.read_bytes()):
   if k not in ['build','jn_aud','jn_bay','jn_labs'] and not k.endswith('_base'):continue
   if v.shape!=(8,3):continue
   if np.ptp(v[:4,2])>.07 or np.ptp(v[4:,2])>.07:continue
   h=(v[4,2]-v[0,2])/M
   if h<2.82:continue
   if np.max(np.abs(v[:4,:2]-v[4:,:2]))>.05:continue
   q=v[:4,:2]
   a=q[1]-q[0];b=q[3]-q[0]
   if abs(q[0]+q[2]-q[1]-q[3]).max()>.27:continue
   if np.linalg.det([a,b])<=0:continue
   w,l=sorted((np.linalg.norm(a)/M,np.linalg.norm(b)/M))
   if tag=='shell':
    if w<3.956 or h<6.61 or h*l*w<886.:continue
   elif tag in ('academy','deyi'):
    if w<3.61 or h<5.6:continue
   elif tag=='gymwing':
    if w<.321 or l*h<163.:continue
   elif tag=='gym':
    if w<1.142 or h*l<75.:continue
   elif tag=='food':
    if w<.34 or h*l<47.:continue
   elif tag=='jingxiu':
    if w<.15 or h*l<71:continue
   elif tag=='runyuan':
    if w<1.04 or h*l<43.:continue
   elif tag=='library':
    if w<.127 or h*l<81.:continue
   # Inset horizontal and vertical sides independently. Using an inner
   # convex quad also keeps this valid at buildings under map distortion.
   v0=v.copy()
   margin=min(1.95,w*M*.061)
   base=q.mean(0)
   c=(q-base)*(1.-margin*2/(w*M))+base
   z0=v[0,2]+1.44;z1=v[4,2]-1.44
   if np.max(abs(c))>R-12:continue
   yield h*l,tag,c,z0,z1
def write(m):
 pool=sorted(blocks(),key=lambda u:-u[0])
 counts=Counter()
 for area,tag,c,z0,z1 in pool:
  if tag=='shell' and counts[tag]>=135:continue
  m.begin('func_occluder',StartActive=1,StartDisabled=0)
  m.solid(c,z0,z1,mat='TOOLS/TOOLSOCCLUDER')
  m.end()
  counts[tag]+=1
 print('Occluders',sum(counts.values()),dict(counts),flush=True)
if __name__=='__main__':
 print(Counter(q[1]for q in blocks()))
