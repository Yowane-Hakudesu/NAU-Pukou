"""Produce the content-only payload from the verified release mirror."""
from pathlib import Path
import sys,subprocess,json,os,hashlib
from cfg import HERE,ROOT,bc
import verify_gma as vg
from distribution import MAP,DIST
OUT=HERE/'upload'
GMA=OUT/(MAP+'.gma')
CHECK=HERE/'integrity.json'
TOOL=bc.GROOT/'bin/win64/gmad.exe'
vg.source=DIST
def hash_file(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def preflight():
 assert DIST.parent.resolve()==HERE.resolve() and not DIST.is_symlink()
 assert (DIST/('maps/'+MAP+'.bsp')).is_file()
 scripts={p.relative_to(DIST).as_posix()for p in DIST.rglob('*.lua')}
 assert scripts=={'lua/autorun/nau_reservoirs.lua','lua/nau_pukou/water_data.lua'},scripts
 for f in scripts:
  b=(DIST/f).read_bytes()
  for s in (b'nau_temp',b'NAU.Test',b'SetModelScale',b'SetWalkSpeed',b'SetHull',b'SetViewOffset',b'SetGravity',b'SetRunSpeed',b'StartCommand',b'PlayerSpawn',b'RunConsoleCommand'):
   assert s not in b,s
 assert (DIST/'addon.json').is_file()
def checked():
 assert GMA.is_file()and set(OUT.iterdir())=={GMA}
 table=json.loads(CHECK.read_text('ascii'))
 assert table['bytes']==GMA.stat().st_size and 2**30<table['bytes']<2**31
 assert hash_file(GMA)==table['sha256']
 return table
def package():
 preflight()
 OUT.mkdir(exist_ok=True)
 assert TOOL.is_file() and not list(OUT.iterdir()),'Require an empty new release payload directory'
 with (HERE/'pack.log').open('wb')as log:
  subprocess.run([TOOL,'create','-folder',DIST,'-out',GMA],cwd=HERE,stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 table=vg.verify(GMA)
 CHECK.write_text(json.dumps(table,indent=2)+'\n',encoding='ascii')
 assert checked()==table
if __name__=='__main__':
 if '--verify'in sys.argv:
  preflight()
  assert vg.verify(GMA)==checked()
 else:package()
