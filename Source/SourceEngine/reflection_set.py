"""Convert the selected square views from the build's own GMod screenshots."""
from day_materials import env_cube,glass
from build_config import *
import hydro,ponds

def bake():
 init()
 for j in range(1,27):
  key='D' if j in (26,20) else 'A' if j<=10 else 'B' if j<=20 else 'C'
  env_cube(DEV/('qapressBasin'+key),j,'pool_%02d'%j,256,.61 if j>=22 else .89)
 glass('pressProbeB')
 hydro.setup()
 ponds.write_materials()
 print('Wrote all 26 secondary probe sets and 8 architectural probes.')
if __name__=='__main__':bake()
