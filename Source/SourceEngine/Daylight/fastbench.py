"""Change only draw distances on the temporary copy of a compiled test map.
Use for A/B timings before the next full geometry compile. A release always
goes through the regular VMF, VBSP, VVIS and VRAD workflow."""
from cfg import *
from campusmap import water_script
def unpack(b,k):
 o,n,v,_=struct.unpack_from('<4I',b,8+16*k)
 return o,n
def modelrows(b):
 assert b[:4]==b'VBSP'
 i,n=unpack(b,35)
 cnt=struct.unpack_from('<I',b,i)[0]
 for j in range(cnt):
  c,h,v,m,size=struct.unpack_from('<4sHHII',b,i+4+16*j)
  if c!=b'prps':continue
  assert v==10 and h==0
  nm=struct.unpack_from('<I',b,m)[0]
  names=[b[x:x+128].split(b'\0')[0].decode('ascii').replace('\\','/').rpartition('/')[-1][:-4]for x in range(m+4,m+4+128*nm,128)]
  l=m+4+128*nm;nl=struct.unpack_from('<I',b,l)[0];o=l+4+2*nl
  nt=struct.unpack_from('<I',b,o)[0]
  assert nt*72==m+size-o-4
  for k in range(nt):
   x=o+4+k*72
   yield names[struct.unpack_from('<H',b,x+24)[0]],x
def fade(b,x,d1,d2):
 struct.pack_into('<2f',b,x+36,d1,d2)
 flags=struct.unpack_from('<I',b,x+68)[0]
 struct.pack_into('<I',b,x+68,flags|1 if d2 else flags&~1)
def bench(args):
 pc=HERE/'pilot'
 assert (pc/'SOURCE_TEST_ONLY.txt').is_file()
 f=pc/'maps/gm_nau_pukou.bsp';assert not f.samefile(HERE/'gm_nau_pukou.bsp')
 b=bytearray(f.read_bytes())
 o,n=unpack(b,0);e=b[o:o+n]
 change=0
 for name,x in modelrows(b):
  dist=None
  if name.startswith('h2_'):dist=4
  if '--cut'in args:
   if name.startswith('a2_lec'):dist=1220
   elif name.startswith('a2_desk'):dist=1190
   elif name.startswith('lx_furn'):dist=1800
   elif name.startswith('n2_prop_streetpole_'):dist=4900
  if dist is not None:
   fade(b,x,round(.775*dist),dist);change+=1
 if '--nowater' not in args:
  water_script()
  if '--cheap' in args:
   q=ASSET/'surface.vmt'
   q.write_text(q.read_text().replace('"$forceexpensive" "0"','"$forcecheap" "1"'),encoding='ascii')
  if '--dry' in args:
   q=STAGE/'lua/autorun/nau_reservoirs.lua'
   q.write_text(q.read_text('utf8').replace('local on=true','local on=false'),encoding='utf8')
  e=e.replace(b'"cheapwaterstartdistance" "11200"',b'"cheapwaterstartdistance" "02740"').replace(b'"cheapwaterenddistance" "15000"',b'"cheapwaterenddistance" "04700"')
  assert len(e)==n
  b[o:o+n]=e
 f.write_bytes(b)
 print('test-only changes',change,'carriers')
if __name__=='__main__':bench(sys.argv)
