"""One continuous, height-based riparian blend over the campus terrain.
UV.x gives local height above the water datum. UV.y is inland distance.
"""
from campus_io import *
from functools import lru_cache
import cv2
cv2.setNumThreads(1)
@lru_cache(1)
def mask():
 lakes=json.loads((NAV/'lakes.json').read_bytes())
 materials=np.zeros((2401,2401),'uint8')
 levels=[0.]
 for i,zone in enumerate(lakes):
  polygon=np.rint(np.array(zone['shore'])*np.array([1.,-1.])+1200.).astype('i')
  cv2.fillPoly(materials,[polygon],i+1)
  levels.append(zone['z'])
 # Labels are taken from the filled polygons, not their centroids.
 wet=np.uint8(materials==0)
 dist,label=cv2.distanceTransformWithLabels(wet,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
 active=wet==0
 limits=np.zeros(label.max()+1,'f')
 limits[label[active]]=np.array(levels,'f')[materials[active]]
 return limits[label],dist
def bank_field(p):
 level,d=mask()
 v=np.rint(p[:,[0,2]]).astype('i')+1200
 I=(v[:,1].clip(0,2400),v[:,0].clip(0,2400))
 return np.stack(((p[:,1]-level[I]).clip(-14.,33.),d[I].clip(0.,61.)),axis=1).astype('f')

