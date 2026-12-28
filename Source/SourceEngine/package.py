"""Stage the self-contained map. --install writes only our named local addon.
No workshop calls, account changes, hooks outside the map, or stock assets."""
from build_config import *
from model_entities import packs
import hashlib
from PIL import ImageOps
DEST=PKG/'nau_pukou'
TITLE='NAU Pukou | Campus walk'
def sync(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.is_file():
  a,b=src.stat(),dst.stat()
  if a.st_size==b.st_size and abs(a.st_mtime-b.st_mtime)<.0001:return
 shutil.copy2(src,dst)
def assemble():
 files={}
 def stage(f,path=None):
  assert f.is_file(),f
  name=str(path or f.relative_to(GAME)).replace('\\','/')
  assert name not in files and '..' not in name and not name.startswith('/')
  files[name]=f
 stage(DEV/(os.getenv('NAU_TEST_WORLD',MAP)+'.bsp'),'maps/'+MAP+'.bsp')
 thumb=DEV/'thumb.png'
 if not thumb.is_file() or (ROOT/'Renders'/'NAU_03.png').stat().st_mtime>thumb.stat().st_mtime:
  with Image.open(ROOT/'Renders'/'NAU_03.png') as pic:
   ImageOps.fit(pic.convert('RGB'),(512,512),Image.Resampling.LANCZOS).save(thumb)
 # The selected square icon is made with the production GMod capture.
 icon=PKG/'Workshop'/'gm_nau_pukou.png'
 if icon.exists():
  with Image.open(icon)as pic:
   assert pic.format=='PNG' and pic.size==(512,512)
  thumb=icon
 stage(thumb,'maps/thumb/'+MAP+'.png')
 for f in ['autorun/nau_pukou.lua','nau_pukou/places.lua','nau_pukou/mask.lua','nau_pukou/flight.lua','nau_pukou/album.lua','nau_pukou/guide.lua','autorun/nau_reservoirs.lua','nau_pukou/water_data.lua']:
  stage(GAME/'lua'/f)
 for cat in [TEXTURES,GAME/'materials'/'skybox']:
  for f in sorted(cat.iterdir()):
   if f.suffix in ['.vtf','.vmt'] and f.stem not in ['smoke','quick']:stage(f)
 n=0
 if os.getenv('NAU_USE_SUN')=='1':
  from silk import NAME
  n+=1
  for ext in ('.mdl','.vvd','.dx80.vtx','.dx90.vtx','.ani'):
   f=MODELS/(NAME+ext)
   if f.is_file() or ext in ('.mdl','.vvd','.dx90.vtx'):stage(f)
 for section in packs():
  for model in section['models']:
   n+=1
   name=model['name']
   for ext in ['.mdl','.vvd','.dx80.vtx','.dx90.vtx','.phy']:
    f=MODELS/(name+ext)
    if ext!='.phy' or f.is_file():stage(f)
 for name,src in files.items():sync(src,DEST/name)
 header={'title':TITLE,'type':'map','tags':['realism','roleplay'],'ignore':[]}
 (DEST/'addon.json').write_text(json.dumps(header,indent=2),encoding='utf8')
 unexpected=[f for f in DEST.rglob('*')if f.is_file() and f.name!='addon.json' and f.relative_to(DEST).as_posix() not in files]
 assert not unexpected,unexpected
 print('Staged',len(files),'files',n,'models',round(sum(f.stat().st_size for f in files.values())/2**20,2),'MiB',flush=True)
 return files
def local(files):
 dst=GROOT/'garrysmod'/'addons'/'nau_pukou_local'
 assert dst.resolve()==dst and dst.parent.is_dir()
 if dst.is_dir() and any(dst.iterdir()):
  assert (dst/'addon.json').is_file() and json.loads((dst/'addon.json').read_bytes())['title']==TITLE, 'This folder is occupied by another addon'
 for name in ['addon.json',*files]:
  target=dst/name
  assert target.resolve().is_relative_to(dst)
  sync(DEST/name,target)
 print('Installed',dst,flush=True)
def gma():
 exe=TOOLS/'gmad.exe'
 if not exe.is_file():exe=GROOT/'bin'/'gmad.exe'
 out=DEV/'nau_pukou.gma'
 with (LOG/'gmad.txt').open('wb') as f:
  result=subprocess.run([exe,'create','-folder',str(DEST),'-out',str(out)],stdout=f,stderr=subprocess.STDOUT,cwd=DEV,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 print((LOG/'gmad.txt').read_text(errors='replace')[-390:])
 assert result.returncode==0 and out.is_file()
 with out.open('rb')as f:assert f.read(4)==b'GMAD'
 print('Verified GMA via GMad',out.stat().st_size)
if __name__=='__main__':
 init()
 files=assemble()
 if '--check' in sys.argv:gma()
 if '--install' in sys.argv:local(files)

