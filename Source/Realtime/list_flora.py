import bpy
from pathlib import Path
for t in ['island_tree_01','tree_small_02','shrub_01','shrub_02']:
 with bpy.data.libraries.load(str((Path('assets')/t/(t+'.blend')).resolve()),link=False) as (a,b):
  print(t,a.objects[:22])
  b.objects=[o for o in a.objects if (o.startswith(t+'_LOD') or '_b_LOD' in o)and not o.endswith(('LOD0','LOD1'))]
 for ob in b.objects:
  print(ob.name,len(ob.data.polygons),[k.name for k in ob.data.materials])

