"""Reproject all base colors, retaining per-cell irradiance calculations."""
from shadeland import *
import neutral,hashlib
OUTPUT=TMP/'refinish'
OUTPUT.mkdir(exist_ok=True)
def place(name):
 # More than one irradiance solution may exist for a patch after a local edit.
 return max(SHADES.glob(name+'_*.npy'),key=lambda f:f.stat().st_mtime_ns)
def redo():
 atlas=neutral.atlas()
 co=terrain2.inverse_map()
 changes=[]
 rows=list(terrain2.choices())
 rows.sort(key=lambda r:(r[-1]not in ['walk0114','walk1009','walk0807','walk0512'],not r[-1].startswith('walk')))
 for *a,name in rows:
  if '--only'in sys.argv and name not in sys.argv:continue
  target=OUTPUT/(name+'.npy')
  if '--skip' in sys.argv and target.is_file():continue
  terrain2.paint(*a,name,atlas,co,cache=OUTPUT)
  old=np.load(BASECOLOR/(name+'.npy'),mmap_mode='r')
  base=np.load(target,mmap_mode='r')
  changed=sum(int(np.count_nonzero((old[i:i+208]!=base[i:i+208]).any(2)))for i in range(0,len(base),208))
  changes.append([name,changed])
  if changed:
   fields=np.load(place(name),mmap_mode='r')
   out=tint(base,fields)
   vtf(OUTPUT/name,out,clamp=True,extra=18)
   if name in ('walk0114','walk1009','walk0807','walk0512','ground03'):
    pic=Image.fromarray(out);pic.thumbnail((1520,1520));pic.save(OUTPUT/(name+'.jpg'),quality=96)
   del fields,out
  print('Resampled',name,changed,years(),flush=True)
  del old,base
  gc.collect()
 writejs(OUTPUT/'resampled.json',changes)
def commit():
 import installgrade
 count=0
 for *a,name in terrain2.choices():
  new=OUTPUT/(name+'.npy')
  out=OUTPUT/(name+'.vtf')
  orig=BASECOLOR/new.name
  assert new.stat().st_size==orig.stat().st_size
  if out.exists():
   assert out.stat().st_size==(PREVIEW/out.name).stat().st_size
   shutil.copy2(out,PREVIEW/out.name)
   shutil.copy2(new,orig)
   count+=1
  else:assert hashlib.sha256(new.read_bytes()).digest()==hashlib.sha256(orig.read_bytes()).digest()
 print('Remapped',count,'road surface sets')
 installgrade.install()
if __name__=='__main__':
 if '--install'in sys.argv:commit()
 else:redo()
