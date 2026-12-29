"""Swap in the complete graded terrain after all atlases are ready."""
from cfg import *
import terrain2,hashlib
def install():
 jobs=[]
 for *_,name in terrain2.choices():
  out=ASSET/(name+'.vtf')
  f=TMP/'graded'/out.name
  assert f.is_file() and f.stat().st_size==out.stat().st_size,(name,f)
  with f.open('rb')as h:assert h.read(4)==b'VTF\0'
  jobs.append((f,out))
 assert len(jobs)==55
 report={}
 for f,out in jobs:
  fn=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
  sha=fn(f)
  if sha!=fn(out):shutil.copy2(f,out)
  assert sha==fn(out)
  report[f.name]=sha
 writejs(TMP/'graded'/'installed.json',report)
 print('Verified',len(jobs),'terrain maps',round(sum(a.stat().st_size for a,b in jobs)/2**20,2),'MiB',flush=True)
if __name__=='__main__':install()
