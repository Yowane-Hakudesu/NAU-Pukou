"""Produce local, centimetre-scale collision and spawn data for each interior.
The five Deyi levels connect through analytic treads, using the exact paths
recorded when the Blender stairs were created.
"""
from campus_io import *
import zipfile,cv2 as cv
from geom import rect
from shapely.geometry import shape
import shapely as sh
cv.setNumThreads(1)
def get(key):
 with zipfile.ZipFile(SRC/(key+'.nau')) as z:
  return json.loads(z.read('scene.json'))
def navmask(key,masks,ppm,x0,z0,heights,spawns,extents,stairs=[],more=None):
 h,w=masks[0].shape
 unrolled=np.concatenate(masks,axis=0).astype('u1')
 payload=unrolled.tobytes()
 (OUT/(key+'.walk')).write_bytes(struct.pack('<I',len(payload))+zstd.compress(payload,level=8))
 sub=dict(w=w,h=h,ppm=ppm,x0=x0,z0=z0,floors=heights,portals=spawns,limits=extents,stairs=stairs)
 if more is not None:sub.update(more)
 return sub
def raster(field,ppm,x0,z0):
 def poly(points,val=0):
  xy=np.int32(np.rint((np.array(points)[:,:2]*[1.,-1.]-[x0,z0])*ppm))
  cv.fillPoly(field,[xy],val)
 return poly
def cam(name,num,origin=0.,elevation=None):
 with (GAME/'Metadata'/'cameras.csv').open(encoding='utf-8-sig')as f:
  r=next(o for o in csv.DictReader(f)if o['blend'].startswith(name)and int(o['frame'])==num)
  def cvt(q):return [float(r[q+'_E'])-origin,float(r[q+'_Z']),-float(r[q+'_N'])]
  return dict(frame=num,title=r['title'],eye=cvt('eye'),target=cvt('target'),lens=float(r['lens_mm']))
def choose(m,ppm,x0,z0,p):
 hp,wp=m.shape;u,v=round((p[0]-x0)*ppm),round((p[2]-z0)*ppm)
 if u>=0 and v>=0 and u<wp and v<hp and m[v,u]>0:return p
 yy,xx=np.nonzero(m)
 j=np.argmin((xx-u)**2+(yy-v)**2)
 pos=[float(xx[j])/ppm+x0,p[1],float(yy[j])/ppm+z0]
 return pos
def stand(s,field,ppm,x0,z0,z):
 q=s['eye']
 q[1]=z
 p=choose(field,ppm,x0,z0,q)
 if np.linalg.norm(np.subtract(p,q))>.18:print('reposition',s['title'],np.round(q,2),np.round(p,2))
 s.update(feet=p)
 return s
def library():
 a=get('study')
 with zipfile.ZipFile(SRC/'study.nau') as z:nav=json.loads(z.read('navigation.json'))
 ppm=16;x0=-69;z0=-81
 floors=[];stairs=[];height=[];spawns=[]
 groups=defaultdict(list)
 for j in range(0,len(nav['flights']),2):
  first,second=nav['flights'][j:j+2]
  groups[first['core']].append([first,second])
 for i,runs in groups.items():
  a0,a1=runs[0]
  p,q=a0['line'];s,t=a1['line']
  stairs.append(dict(core=i,x=(p[0]+t[0])*.5,z=-p[1],levels=len(runs),run=q[1]-p[1],offset=(t[0]-p[0])*.5,treads=a0['steps']))
 for floor in nav['floors']:
  l=floor['level'];z=floor['z']
  mask=np.zeros((2112,1896),'u1')
  poly=raster(mask,ppm,x0,z0)
  for g in sh.get_parts(shape(floor['plan'])):
   poly(g.exterior.coords,255)
   for ring in g.interiors:poly(ring.coords)
  for name,x,y,p,w,d,h,ang in a['colliders']:
   if p+h<=z+.061 or p>=z+1.919:continue
   poly(rect(x,y,w,d,ang))
  for t in stairs:
   if t['levels']+1<l:continue
   # Exclude the stair well. Add a portal strip before body-radius dilation,
   # so player can take a step through the junction without hitting a seam.
   poly(rect(t['x'],-t['z']+2.964,3.75,5.95))
   if l<=t['levels']:poly(rect(t['x']-t['offset'],-t['z']+.04,1.572,1.236),255)
   if l>1:poly(rect(t['x']+t['offset'],-t['z']+.04,1.572,1.236),255)
  mask=(cv.distanceTransform(mask,cv.DIST_L2,5)>ppm*.257).astype('u1')
  height.append(z);floors.append(mask)
  if l<=3:
   spawns.append(stand(cam('Deyi',[6,9,10][l-1]),mask,ppm,x0,z0,z))
  else:
   s=stairs[0]
   p=[s['x']+s['offset'],z,s['z']+1.12]
   spawns.append(dict(frame=0,title=str(l)+' 楼',feet=choose(mask,ppm,x0,z0,p),target=[p[0]+6.44,z+1.46,p[2]+7.89],lens=23))
 for j in (7,8):
  spawns.append(stand(cam('Deyi',j),floors[0],ppm,x0,z0,height[0]))
 return navmask('Deyi',floors,ppm,x0,z0,height,spawns,[[-65,6.68,-78],[45,28.62,43.75]],stairs)
def room(key,code,frames):
 is_q=key.startswith('Qin')
 k='qinroom'if is_q else 'classroom'
 a=get(k)
 t=next(t for t in a['manifest'] if t['code']==code)
 ox=t['x'];oy=t['y']
 x0,z0=-6.,-6.;ppm=86
 field=np.zeros((1033,1033),'u1')
 poly=raster(field,ppm,x0,z0)
 poly(rect(0,0,t['width'],t['depth']),255)
 for label,x,y,z,w,d,h,ang in a['colliders']:
  if abs(x-ox)>5.9 or z>1.85 or z+h<.253:continue
  poly(rect(x-ox,y-oy,w,d,ang))
 for name,group,positions in a['instances']:
  if not 'Chair'in name:continue
  for x,y,z,sx,sy,sz,angle,*rest in positions:
   if abs(x-ox)<5.9:poly(rect(x-ox,y-oy,.438*sx,.445*sy,math.degrees(angle)))
 field=(cv.distanceTransform(field,cv.DIST_L2,5)>.223*ppm).astype('u1')
 spawns=[]
 for fr in frames:
  view=cam('Qinyu' if is_q else 'Class',fr,ox)
  if is_q and key=='QinS'and fr==1:view['eye'][0]=1.07
  spawns.append(stand(view,field,ppm,x0,z0,0.))
 xmax=t['width']*.5-.077;zmax=t['depth']*.5-.097
 return navmask(key,[field],ppm,x0,z0,[0],spawns,[[-xmax,.301,-zmax],[xmax,t['height']-.184,zmax]],more={'origin':ox})
def stadium(event):
 a=get('arena')
 key='Ceremony'if event else 'Arena'
 x0,z0=-27.,-32.;ppm=34
 field=np.zeros((2178,1838),'u1');poly=raster(field,ppm,x0,z0)
 poly(rect(0,0,38.81,21.66),255)
 if event:
  for name,group,positions in a['instances']:
   if name!='Folding':continue
   for x,y,z,sx,sy,sz,angle,*rest in positions:
    poly(rect(x,y,.434,.441,math.degrees(angle)))
  poly(rect(14.32,0,9.41,20.682,0))
 else:
  for name,x,y,z,w,d,h,ang in a['colliders']:
   if name=='S12-B':poly(rect(x,y,w,d,ang))
 field=(cv.distanceTransform(field,cv.DIST_L2,5)>.225*ppm).astype('u1')
 z=.037 if event else .02
 spawns=[]
 for fr in ([5,6,7,8] if event else [2,1,3,4]):
  q=cam('Arena',fr)
  if fr in [1,4,5,6,8]:
   q.update(free=True,feet=[q['eye'][0],q['eye'][1]-1.655,q['eye'][2]])
  else:q=stand(q,field,ppm,x0,z0,z)
  spawns.append(q)
 return navmask(key,[field],ppm,x0,z0,[z],spawns,[[-26.03,.3,-30.31],[26.03,19.52,30.31]])
def all():
 data={'Deyi':library(),'Arena':stadium(False),'Ceremony':stadium(True)}
 for key,code,frames in [('Classroom','CLS-Sample',[2,3,4,1]),('QinS','S',[1,2,3]),('QinN1','N1',[4,5]),('QinN2','N2',[6,7]),('Qin13','Q13',[15]),('Qin10','Q10',[19,20])]:
  data[key]=room(key,code,frames)
 for key,r in data.items():
  print(key,r['w'],r['h'],len(r['floors']),[np.round(p['feet'],2).tolist()for p in r['portals']])
 put_data('interiors.json',data)
 viewpoints()
def viewpoints():
 shots=[]
 with (GAME/'Metadata'/'cameras.csv').open(encoding='utf-8-sig')as f:
  for row in csv.DictReader(f):
   if row['blend']=='NAU_Pukou.blend':
    shots.append(dict(id=int(row['frame']),label=row['title'],eye=[float(row['eye_'+k]) for k in 'ENZ'],target=[float(row['target_'+k]) for k in 'ENZ'],lens=float(row['lens_mm']or 40)))
 put_data('cameras.json',shots)
if __name__=='__main__':all()

