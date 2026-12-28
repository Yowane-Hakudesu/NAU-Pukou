"""Assemble the 1 m working model. Uses the bundled numerical site data.
Set NAU_STAGE=survey to stop after grading and alignment for review.
"""
from geom import *
from terrain import G
import deyi,architecture,sports,roads,hillgarden
if __name__=='__main__':
 random.seed(81121)
 import fenestration
 if not (ROOT/'Textures/Glass/Opening_LightData_2K.png').exists():fenestration.bake(ROOT)
 start()
 deyi.build();architecture.build();sports.build()
 G.starts()
 G.water()
 G.platforms()
 import weiyu
 weiyu.grade()
 import runyuan
 hillgarden.grade();runyuan.grade();roads.align();hillgarden.paths()
 import cadre
 cadre.grade()
 import colleges
 colleges.grade()
 import island
 island.grade()
 import footpaths
 footpaths.grade()
 import grading,surroundings
 surroundings.build()
 grading.apply();grading.seal_banks()
 import parking
 parking.grade()
 phase=os.environ.get('NAU_STAGE','full')
 if phase!='check':
  G.terrain_mesh()
 if phase=='full':
  roads.dress()
  import lakeside,entrance,props,grove,eastgarden
  lakeside.build();entrance.build()
  props.build();eastgarden.build();hillgarden.build();grove.build()
  import qinyuan
  qinyuan.build()
  import amphitheatre
  amphitheatre.edge()
  runyuan.platform()
  import region
  region.build()
  import shade_trees
  shade_trees.build()
  import neighbors
  neighbors.window();neighbors.bank();island.build()
  footpaths.build()
  import pondwalk
  pondwalk.bank()
  import contact
  contact.settle()
  import homecoming
  homecoming.finalize()
 write_json('roads.json',[{'name':r['name'],'kind':r['kind'],'w':r['w'],'line':r['p'].round(3),'z':(G.sample(*r['p'].T)+r.get('dh',.09)).round(4)}for r in G.roads])
 write_json('lakes.json',[{'name':name,'z':z,'shore':p}for name,p,z,_ in G.LAKES])
 write_json('perimeter.json',G.exterior)
 done()

