"""Height of the topmost solid campus surface. Used for detecting shelter
and inexpensive visibility checks of the extra reflected camera."""
from campus_io import *
from occlusion import trace_setup
from footing import compact
def raster():
 side=2049
 s,refs=trace_setup(['Campus'])
 H=np.array(Image.open(NAV/'WalkHeight.png'),dtype='<u2')[::2,::2].astype('f')*.001-16.
 cover=H.copy()
 for j in range(0,side,72):
  z,x=np.mgrid[j:min(side,j+72),:side]
  p=np.column_stack((x.ravel()-1024,np.full(x.size,172.),z.ravel()-1024)).astype('f')
  d=np.zeros_like(p);d[:,1]=-1.
  depth=s.run(p,d,query='DISTANCE',dists=np.full(len(p),207.,'f'))
  surf=172.-depth.reshape(x.shape)
  cover[j:j+len(x)]=np.maximum(cover[j:j+len(x)],surf)
 # Preserve the representative height of each 1m footprint, in centimetres.
 data=np.uint16(np.rint(np.clip((cover+32.)*100.,0,65500.)))
 compact('roof',data)
 print('Sheltered',np.count_nonzero(cover-H>1.9),'m²  min/max',float(cover.min()),float(cover.max()))
if __name__=='__main__':raster()
