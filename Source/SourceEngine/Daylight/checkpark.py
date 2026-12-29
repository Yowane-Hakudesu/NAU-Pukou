from cfg import *
from northline import lane
from phys_qc import spmatrix
def shape(name):
 src=(SMD/(name+'_phys.smd')).read_bytes().partition(b'\ntriangles\n')[2].partition(b'end\n')[0]
 f=np.fromstring(src.replace(b'ramp\n',b' '),sep=' ',dtype='f').reshape(-1,9)
 return np.unique(np.ascontiguousarray(f[:,[2,1,3]]*np.array([-1.,1.,1.],'f')),axis=0)
def axyp(xyz):
 x,y=invxy(*xyz.T[:2])
 return np.array([x-lane(y),y]).T
def vals(q):
 return tuple(np.round(q.min(axis=0),3).tolist()),tuple(np.round(q.max(axis=0),3).tolist())
def park():
 for r in js(BUILDS/'north.json')['instances']:
  name=r['model']
  if 'car'not in name:continue
  o=np.array(r['origin'])
  if o[1]>13730:continue
  pts=shape(name)
  print(name,'yaw',r['yaw'],'hull',vals(pts),'loc',np.round(axyp(o),3),'bay',vals(axyp(pts@spmatrix(r)+o)))
if __name__=='__main__':park()
