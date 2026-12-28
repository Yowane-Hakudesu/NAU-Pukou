"""Photographic backdrop housing inside the world limit."""
from compile_models import *
def run():
 scene=World()
 pool=Pool('border')
 groups=[]
 for k,items in scene.ids.items():
  if not k.startswith(('context','district')):continue
  use=[p for p in items if scene.around(p)]
  if not use:continue
  T,K,U=scene.base(k)
  for p in use:
   V=scene.transform(T,p)
   if np.max(np.abs(V[:,:,:2]-ORIENT[:2]))>R/HU-.3:continue
   pool.add(V,K,U,'street',cell=192,label=k)
 pool.done()
if __name__=='__main__':init();run()

