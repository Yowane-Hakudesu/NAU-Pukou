"""Read QA evidence from an extracted archive. No network or engine-side changes."""
from cfg import *
import zlib,re,pack
def test(run):
 p=HERE/('qa'+run)
 s=(p/'server.txt').read_text('utf8')
 c=(p/'client.txt').read_text('utf8')
 spec=js(p/'views.txt')
 assert spec==js(HERE/(run+'.json'))
 assert 'ERROR'not in c+s and 'COMPLETE'in c and 'concluding'in s
 check=str(zlib.crc32((pack.DIST/'maps/gm_nau_pukou.bsp').read_bytes()))
 assert check==str(spec['crc']) and ('mapcrc '+check+' expected '+check) in s
 assert s.count('safe true')==10 and 'safe false'not in s
 assert 'Gamemode sandbox scale 1 feet' in s and 'legacy hooks 0' in s
 assert 'walk 200 run 400 jump 200 gravity 0 step 18' in s
 assert 'weapon_physgun true' in s and 'gmod_tool true' in s
 assert 'Spawned models/props_c17/oildrum001.mdl valid true scale 1'in s
 count=(HERE/'trials/bodies.bin').stat().st_size//24
 assert f'intersections {count} missed 0' in s
 rows=js(p/'traces.txt')
 assert not js(p/'failed.json')
 assert len(rows)==len(spec['expect']) and set(spec['expect'])==set(r[0]for r in rows)
 ran={};passed={};views={v[0]:v for v in spec['views']}
 for line in s.splitlines():
  m=re.search(r' (\S+) walk (from|to) ([-0-9. ]+) floor (\w+)',line)
  if m:
   n,k,pos,g=m.groups();x=np.fromstring(pos,sep=' ')
   if k=='from':ran[n]=x;continue
   v=views[n]
   d=(x-ran[n])@rot(-v[3])
   rate=d[0]/(v[5]*200.)
   if not(.9<rate<1.111 and g=='true'):print('check path',n,rate,g,flush=True)
   assert .9<rate<1.111 and g=='true',(n,rate,g)
   passed[n]=round(float(rate),4)
 assert set(passed)==set(v[0]for v in views.values()if v[5])
 for a in ('jeep_north','jeep_south'):
  assert f'drive {a} entered true' in s and f'drive {a} pass time' in s
 for case,opt in [('on',0),('off',1),('back',0)]:
  assert f'reflect_{case}_0 primary {opt} hdr true'in c
 temp=js(p/'temporal.json')
 assert len(temp)==16
 print('Temporal p95',max(i['p95']for i in temp.values()),'max fraction >22',max(i['fraction_gt_22']for i in temp.values()))
 assert max(i['fraction_gt_22']for i in temp.values())<.01
 shots=list(p.glob('*.jpg'))
 assert len(shots)>=len(views)
 report=dict(map_crc32=check,screen=[spec['width'],spec['height']],safe_starts=10,scale=1,walk=200,run=400,legacy_hooks=0,vehicle_drives=['jeep_north','jeep_south'],hulls_sampled=count,trace_checks=len(rows),failed=0,walk_segments=len(passed),captures=len(shots),water=['on','off','back'],temporal=temp)
 print('Validated',len(shots),'captures',len(passed),'walks',len(rows),'traces',count,'physical centres and both drives',flush=True)
 return report
if __name__=='__main__':
 name=sys.argv[1]
 report=test(name)
 report['sha256']=pack.checked()['sha256']
 writejs(HERE/('qa'+name)/'verified.json',report)
