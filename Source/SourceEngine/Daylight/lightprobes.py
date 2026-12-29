"""Take six orthogonal photographs per reflection probe, in an isolated GMod run.
The target cube never feeds the current capture and is installed only when
all its faces are readable. Authoring helper, never shipped to the engine."""
from audit import *
import jxplan as jp,bankplan as bank
import day_materials
ANGLES=[(0,0),(0,180),(0,90),(0,-90),(-90,0),(90,0)]
def points():
 original=js(DEV/'pressProbeB.json')['frames'][::6]
 for j,q in enumerate(original[:8]):yield 'scene_'+str(j),xyz(q[1:4]),.93
 g=jp.base()
 yield 'scene_jx',g.where([-28.634,18.91,2.845]),.83
 yield 'scene_hall',V(5264.641,3243.566,278.854),1.12
 yield 'scene_lane',xyz([bank.road(755.51)-.823,755.51,bank.height(755.51)+2.378]),.637
 yield 'rz_cube',xyz([112.526,-82.539,1.918]),1.274
 yield 'scene_inside',V(4892.284,3313.249,118.371),.978
 from roomtone import VIEWS
 for k,q in VIEWS.items():yield k,V(*q),1.471
 for m in js(DEV/'probe_layout.json'):
  j=m['id'];point=xyz(m['pole']+[m['z']+.978])
  if not inside(point,R-56):continue
  point[2]=max(point[2],terrain2.ground(point[:2])+M*1.309)
  if j in {21,22,25,26}:
   point=V(*{21:(-6050,-14020,-20.32),22:(3143,-278,299.44),25:(12890,-2130,100.14),26:(-5809.,7306.,377.39)}[j])
  yield f'pool_{j:02}',point,1.183
def capture(name,include=None,extra=()):
 places={}
 for j,(k,q,blur) in enumerate([*points(),*extra]):
  if include and k not in include:continue
  assert inside(q,R-56),k
  places[k]=[j,q.tolist(),blur]
  for i,(pitch,yaw)in enumerate(ANGLES):view(f'r{j}_{i}',q,pitch,yaw,.841 if i==0 else .301)
 save(name,w=640,h=640)
 f=HERE/(name+'.json')
 writejs(f,dict(**js(f),cubemap=True,points=places))
def sample(folder,index):
 cells=[]
 for i in range(6):
  f=folder/f'r{index}_{i}.jpg'
  data=cv2.imread(str(f))
  assert data is not None and data.shape[0]==data.shape[1] and data.shape[0]>=512,f
  data=cv2.resize(data,(280,280),interpolation=cv2.INTER_AREA)
  cells.append(data)
 return np.array(cells)
def seams(cells):
 # Adjacent horizontal faces, ordered front, left, back, right.
 # +pitch is down in Source. A difference of up to one texel is expected.
 return [round(float(np.abs(cells[j,:,0].astype('f')-cells[k,:,-1]).mean()),2)for j,k in [(0,2),(2,1),(1,3),(3,0)]]
def process(name,install=False):
 info=js(HERE/(name+'.json'))
 folder=HERE/('qa'+name)
 log=(folder/'client.txt').read_text('utf8',errors='replace')
 assert 'COMPLETE' in log and 'ERROR' not in log and 'weapon_physgun' not in '\n'.join(r for r in log.splitlines()if ' r' in r and ' eye ' in r),'contaminated reflection pass'
 out=TMP/'cubemaps'/name
 out.mkdir(exist_ok=True,parents=True)
 day_materials.TEXTURES=out
 audit={}
 for k,(j,q,blur) in info['points'].items():
  data=sample(folder,j)
  x=data.reshape(6,-1,3)
  mx=((x[:,:,0]>180)&(x[:,:,2]>180)&(x[:,:,1]<47)).mean(axis=1)
  audit[k]=dict(id=j,position=q,seams=seams(data),mean=x.mean((1,2)).round(1).tolist(),error=float(mx.max()))
  assert mx.max()<.0025,(k,mx)
  from roomtone import VIEWS
  size=128 if k in VIEWS else 256
  day_materials.env_cube(folder,j,k,side=size,blur=blur)
  dest=out/(k+'.vtf')
  raw=dest.read_bytes()
  assert len(raw)==208+7*(4*size*size-1) and struct.unpack_from('<I',raw,20)[0]&0x4000,k
  if install:shutil.copy2(dest,ASSET/dest.name)
 writejs(out/'audit.json',audit)
 print('cubes',len(audit),'installed'if install else 'preview','seams',round(float(np.mean([v['seams'] for v in audit.values()])),1),flush=True)
 for k,v in audit.items():
  if max(v['seams'])>23 or min(v['mean'])<18 or max(v['mean'])>239:print(k,v)
if __name__=='__main__':
 name=sys.argv[1]
 if '--read'in sys.argv or '--install'in sys.argv:process(name,'--install'in sys.argv)
 else:capture(name,sys.argv[3:] if '--only'in sys.argv else None)
