"""Binary equality and integrity checks for the local distribution and packed copy."""
import sys, json, struct, os, collections, pathlib, zlib, hashlib
from pathlib import Path
pkg=Path(__file__).resolve().parents[2]/'GMod'
source=pkg/'nau_pukou'
def readz(f):
 buf=bytearray()
 while len(buf)<8192:
  b=f.read(1)
  if b==b'\0':return buf.decode("utf8")
  assert b
  buf.extend(b)
 raise ValueError("String too long")
def item(path):
 assert '..' not in path and ':' not in path and path==path.lower()
 assert not any(x in path for x in ('password','token','test1228','autorun/server','autorun/client','desktop.','thumbs.db','steamid'))
 assert path.startswith(('materials/nau/','materials/skybox/','models/nau/','lua/nau_pukou/','lua/autorun/')) or path in ('maps/gm_nau_pukou.bsp','maps/thumb/gm_nau_pukou.png'),path
 assert Path(path).suffix in ('.vmt','.vtf','.vtx','.vvd','.phy','.mdl','.ani','.lua','.bsp','.png')
def verify(file,compare=None):
 table={};hist=collections.Counter()
 d=hashlib.sha256()
 with file.open('rb') as f:
  assert f.read(5)==b'GMAD\x03'
  f.read(16)
  assert readz(f)==''
  title=readz(f);info=json.loads(readz(f));author=readz(f);f.read(4)
  assert info['type']=='map' and 'NAU' in title
  while True:
   k,=struct.unpack('<I',f.read(4))
   if not k:break
   name=readz(f);item(name);hist[Path(name).suffix]+=1
   assert k==len(table)+1 and name not in table
   table[name]=struct.unpack('<QI',f.read(12))
  start=f.tell()
  f.seek(0);header=f.read(start)
  d.update(header)
  whole=zlib.crc32(header)
  for folder in (source,compare):
   if not folder:continue
   diff=({a.relative_to(folder).as_posix() for a in folder.rglob('*') if a.is_file()} ^ set(table)) - {'addon.json'}
   assert not diff,diff
  for name,(size,crc) in table.items():
   assert size>0
   remaining=size;c=0
   with (source/name).open('rb') as a:
    while remaining:
     part=f.read(min(1048576,remaining))
     assert part and a.read(len(part))==part,name
     remaining-=len(part);c=zlib.crc32(part,c);d.update(part);whole=zlib.crc32(part,whole)
    assert not a.read(1)
   assert c==crc,name
   if compare:
    with (compare/name).open('rb')as t:
     total=0;c2=0
     while b:=t.read(1048576):c2=zlib.crc32(b,c2);total+=len(b)
     assert (total,c2)==(size,crc),name
  tail=f.read();d.update(tail)
  assert tail in (struct.pack('<I',whole),b''),(len(tail),tail[:8],hex(whole))
 print('GMAD',title,'files',len(table),dict(hist),'verified','archive CRC',hex(whole))
 print('SHA256',d.hexdigest())
 return dict(files=len(table),kinds=dict(hist),sha256=d.hexdigest(),bytes=file.stat().st_size)
if __name__=="__main__":
 gma=Path(sys.argv[1]) if len(sys.argv)>1 else pkg/'gm_nau_pukou.gma'
 data=verify(gma,Path(sys.argv[2])if len(sys.argv)>2 else None)
 (pkg/'integrity.json').write_text(json.dumps(data,indent=2)+'\n',encoding='ascii')
