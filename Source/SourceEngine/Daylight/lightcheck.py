"""Validate both Valve lighting products, including indoor fixtures and sky."""
import math,struct,numpy as np
from pathlib import Path
from cfg import HERE,writejs
def measure(f):
 b=f.read_bytes()
 assert b[:4]==b'VBSP'
 def raw(i):
  o,size=struct.unpack_from('<ii',b,8+i*16)
  return b[o:o+size]
 result={}
 for key,i,j in [('ldr',15,8),('hdr',54,53)]:
  v=np.frombuffer(raw(i),'<f4').reshape(-1,22)
  pos=v[:,:3];intensity=v[:,3:6]
  assert np.all(np.isfinite(pos)) and len(pos)==100
  assert np.all(intensity>0)
  tex=np.frombuffer(raw(j),dtype='u1').reshape(-1,4)
  radiance=np.ldexp(tex[:,:3].astype('f'),tex[:,3:].view('i1')).mean(1)
  assert len(radiance)>2e5 and np.all(np.isfinite(radiance))
  result[key]=dict(intensity=intensity.tolist(),radiance=radiance,n=tex.nbytes)
 return result
def run():
 log=(HERE/'logs/map_rad.txt').read_text('utf8',errors='ignore')
 file='gm_nau_pukou.bsp'
 old=measure(HERE/'before_explicit_hdr'/file)
 new=measure(HERE/file)
 report={}
 for k in new:
  a,b=old[k]['radiance'],new[k]['radiance']
  assert a.shape==b.shape
  drift=np.abs(np.asarray(old[k]['intensity'])-np.asarray(new[k]['intensity'])).max()
  info=dict(direct_peak_delta=float(drift),world_lights=len(new[k]['intensity']),bytes=new[k]['n'],nonzero=int((b>0).sum()),mean_before=float(a.mean()),mean_after=float(b.mean()),p99_before=float(np.percentile(a,99)),p99_after=float(np.percentile(b,99)))
  print(k,info)
  assert (b>0).sum()>=.98*(a>0).sum()
  assert drift<.5 and np.percentile(b,99)<np.percentile(a,99)*1.24
  report[k]=info
 print('VRAD reporting',log.count('unknown light'),'unknown lights')
 assert log.count('unknown light')==0 and 'LDR worldlights' in log and 'HDR worldlights' in log
 writejs(HERE/'light_report.json',report)
if __name__=='__main__':run()
