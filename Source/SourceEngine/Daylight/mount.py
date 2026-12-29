"""Development-only mirror, mounted with Test.ps1 during the local test only."""
from cfg import *
d=HERE/'pilot'
def link(p,f):
 target=d/p
 if target.is_file():
  if target.samefile(f):return
  target.unlink()
 target.parent.mkdir(parents=True,exist_ok=True)
 os.link(f,target)
def dist():
 from distribution import DIST
 from pack import preflight
 preflight()
 assert not d.exists()
 assert d.resolve().parent==HERE.resolve() and DIST.resolve()==(HERE/'nau_pukou').resolve()
 d.mkdir()
 (d/'SOURCE_TEST_ONLY.txt').write_text('Closed release mirror, local test only.',encoding='ascii')
 files=[p for p in DIST.rglob('*') if p.is_file()]
 for source in files:
  assert not source.is_symlink()
  link(source.relative_to(DIST),source)
 assert {f.relative_to(d)for f in d.rglob('*') if f.is_file()}=={f.relative_to(DIST)for f in files}|{Path('SOURCE_TEST_ONLY.txt')}
 print('Complete distribution mirrored:',len(files),flush=True)
def prep():
 if d.is_dir():assert (d/'SOURCE_TEST_ONLY.txt').read_text('ascii')=='Test workspace. Not for distribution.'
 if not d.exists():
  d.mkdir()
  (d/'SOURCE_TEST_ONLY.txt').write_text('Test workspace. Not for distribution.',encoding='ascii')
 assert (d/'SOURCE_TEST_ONLY.txt').is_file()
 for p in ['materials','lua','models']:
  for f in (STAGE/p).rglob('*'):
   if f.is_file() and f.suffix not in ('.txt','.log','.qc','.smd','.lua.bak'):link(f.relative_to(STAGE),f)
 (d/'maps').mkdir(exist_ok=True)
 shutil.copyfile(HERE/(bc.MAP+'.bsp'),d/'maps'/(bc.MAP+'.bsp'))
 print('Test mirror ready',d)
if __name__=='__main__':
 if '--dist'in sys.argv:dist()
 else:prep()
