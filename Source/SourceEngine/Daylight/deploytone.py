"""Apply individually checked reflection sets and map materials."""
from cfg import *
from filmroll import build
import hashlib
def place():
 tags={}
 for name in ['daycubesb','daycubesc','daycubesd']:
  where=TMP/'cubemaps'/name
  rows=js(where/'audit.json')
  for k,row in rows.items():
   if name=='daycubesc' and k in ['scene_0','rz_cube','scene_2','pool_25']:continue
   assert row['error']<.0025
   tags[k]=(where/(k+'.vtf'),row)
 assert len(tags)==47
 for k,(p,r)in tags.items():
  a=p.read_bytes()
  assert a.startswith(b'VTF') and len(a)in [458953,1835209],(p,len(a))
  if k in ['scene_0','rz_cube','scene_2']:assert max(r['seams'])<28,(k,r)
 print('Reflections',Counter(p.parent.name for p,r in tags.values()))
 assert not (bc.GROOT/'garrysmod/addons/nau_pukou_local').exists()
 build(True)
 for k,(p,r)in tags.items():
  shutil.copy2(p,ASSET/p.name)
  assert p.read_bytes()==(ASSET/p.name).read_bytes()
 writejs(TMP/'cubemaps'/'selection.json',{k:[p.parent.name,r]for k,(p,r)in tags.items()})
 source=(HERE/'nau_reservoirs.lua').read_text('utf8')
 assert 'GetHDREnabled' in source
 (STAGE/'lua/autorun/nau_reservoirs.lua').write_text(source,encoding='utf8')
 p=ASSET/'surface.vmt'
 s=p.read_text('utf8').replace('[.764 .864 .918]','[.713 .827 .878]')
 assert '[.713 .827 .878]'in s
 p.write_text(s,encoding='utf8')
if __name__=='__main__':place()
