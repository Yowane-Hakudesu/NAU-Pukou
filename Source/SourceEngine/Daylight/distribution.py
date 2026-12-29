"""Build a closed dependency set straight from the compiled BSP, MDLs and VMTs.
No authoring meshes, raw references or QA scripts belong to the game."""
from cfg import *
from fastbench import modelrows,unpack
import re
import verify_gma as vg
DIST=HERE/'nau_pukou'
MAP='gm_nau_pukou'
def string(b,o):return b[o:b.index(b'\0',o)].decode('ascii').replace('\\','/').lower()
def meshdeps(b):
 assert b[:4]==b'IDST' and struct.unpack_from('<I',b,4)[0]==48
 count,t,n,c=struct.unpack_from('<4I',b,204)
 assert count<64 and n==1
 root=string(b,struct.unpack_from('<I',b,c)[0])
 assert root=='nau/',root
 for i in range(count):
  off=t+i*64
  yield root+string(b,off+struct.unpack_from('<I',b,off)[0])
def checksums(name,b,phy,files):
 for ext,o in [('dx90.vtx',16),('dx80.vtx',16),('vvd',8),('phy',12)]:
  if ext=='phy' and not phy:continue
  f=MODEL/(name+'.'+ext)
  if not f.is_file() and name=='runze_banners'and ext=='dx80.vtx':continue
  with f.open('rb')as h:ch=h.read(o+4)[o:o+4]
  assert ch==b[8:12],(name,ext,ch,b[8:12])
  files(f)
 a=MODEL/(name+'.ani')
 if name=='runze_banners'and a.is_file():files(a)
def deps(check=True):
 files={}
 def stage(f,n=None):
  n=n or f.relative_to(STAGE).as_posix()
  vg.item(n)
  if not f.is_file():raise FileNotFoundError(f)
  assert n not in files or files[n]==f
  files[n]=f
 bsp=HERE/(MAP+'.bsp')
 stage(bsp,'maps/'+bsp.name)
 icon=ROOT/'GMod'/'Workshop'/('gm_nau_pukou.png')
 if not icon.exists():icon=ORIGINAL/'maps/thumb/gm_nau_pukou.png'
 with Image.open(icon)as im:assert im.format=='PNG'and im.size==(512,512)
 stage(icon,'maps/thumb/'+icon.name)
 for key in ['autorun/nau_reservoirs.lua','nau_pukou/water_data.lua']:stage(STAGE/'lua'/key)
 b=bsp.read_bytes()
 solids=set();names=set()
 for name,off in modelrows(b):
  names.add(name)
  if b[off+30]:solids.add(name)
 i,n=unpack(b,0);ent=b[i:i+n]
 dyn={q.decode('ascii')for q in re.findall(rb'models[\\/]nau[\\/]([a-z0-9_]+)\.mdl',ent)}
 assert dyn=={'runze_banners'},dyn
 names.update(dyn)
 assert names==set(js(TMP/'inmap.json')),(names.symmetric_difference(set(js(TMP/'inmap.json'))))
 print('used',len(names),'model files;',len(solids),'collision files',flush=True)
 i,n=unpack(b,43);surface=set(s.lower().decode('ascii')for s in b[i:i+n].split(b'\0') if s.lower().startswith(b'nau/'))
 surface.update(p.relative_to(STAGE/'materials').with_suffix('').as_posix() for p in (STAGE/'materials/skybox').glob('nau_lao*.vmt'))
 surface.update('nau/level_'+s for s in set(re.findall(r'kind="([a-z]+)"',(STAGE/'lua/nau_pukou/water_data.lua').read_text('ascii'))))
 i=0
 for name in sorted(names):
  f=MODEL/(name+'.mdl');h=f.read_bytes()
  stage(f)
  surface.update(meshdeps(h))
  if check:checksums(name,h,name in solids,stage)
  else:
   for ext in ['vvd','dx90.vtx','dx80.vtx']+(['phy']if name in solids else []):
    stage(MODEL/(name+'.'+ext))
  i+=1
 print('source materials',len(surface),flush=True)
 assert 'nau/surface' in surface and 'nau/seal_blue' in surface
 todo=list(surface)
 seen=set()
 while todo:
  key=todo.pop()
  if key in seen:continue
  seen.add(key)
  f=STAGE/'materials'/(key+'.vmt')
  stage(f)
  for line in f.read_text('latin1').splitlines():
   parts=re.findall(r'"([^"]*)"',line.lower().replace('\\','/'))
   if len(parts)!=2:continue
   k,r=parts
   if not r.startswith(('nau/','skybox/nau_','materials/nau/')):continue
   if k=='$bottommaterial' or k=='include':
    todo.append(r.removeprefix('materials/').removesuffix('.vmt'));continue
   stage(STAGE/'materials'/(r+'.vtf'))
 print('final surface count',len(seen))
 return files
def report(files):
 c=Counter();a=Counter();b=Counter()
 for n,f in files.items():
  c[f.suffix]+=f.stat().st_size
  a[f.suffix]+=1
  if f.suffix=='.vtf':
   with f.open('rb')as h:z=h.read(65)
   assert z[:4]==b'VTF\0'
   fmt=struct.unpack_from('<I',z,52)[0]
   b[fmt]+=f.stat().st_size
 print('count',dict(a))
 print('MiB', {k:round(v/(1<<20),2)for k,v in c.items()})
 print('formats', {k:round(v/(1<<20),2) for k,v in b.items()})
 print('total',sum(a.values()),round(sum(c.values())/(1<<20),3),'MiB')
 return sum(c.values())
def stage(files,dst):
 assert dst.parent==HERE and not dst.exists(),dst
 dst.mkdir()
 for name,f in files.items():
  o=dst/name
  o.parent.mkdir(exist_ok=True,parents=True)
  shutil.copy2(f,o)
 shutil.copy2(ORIGINAL/'addon.json',dst/'addon.json')
 assert {p.name for p in dst.rglob('*.lua')}=={'nau_reservoirs.lua','water_data.lua'}
 print('Staged',dst,flush=True)
if __name__=='__main__':
 files=deps('--quick'not in sys.argv)
 import cutout
 cutout.package(files)
 total=report(files)
 if '--stage'in sys.argv:
  assert total<2**31-2**21
  stage(files,DIST)
